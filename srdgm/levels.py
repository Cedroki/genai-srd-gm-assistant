"""The four levels. Each returns the same result dict so they can be evaluated identically.

Level 0: LLM alone              (same model, same system prompt, no documents, no tools)
Level 1: RAG                    (hybrid BM25 + dense retrieval, RRF, 5 numbered passages, citations)
Level 2: tool-using agent       (hand-written agent loop, 5 tools incl. level-1 search, confirmation)
Level 3: agent + LLM reranking  (ONE change vs level 2: search retrieves 20 candidates, reranked to 5)
"""
import json
import random
import re
from pathlib import Path

from .config import MAX_AGENT_STEPS, MODEL, RERANK_POOL, SYSTEM_PROMPT, TOP_K, CHAR_DIR
from .llm import Timer, Usage, chat
from .retriever import get_retriever
from .tools import TOOL_SCHEMAS, CharacterStore, calculator, dice


def _fmt_passage(n, chunk, max_chars=None):
    text = chunk["text"] if max_chars is None else chunk["text"][:max_chars]
    return f"[{n}] (source: {chunk['source']})\n{text}"


def _result(answer, usage, timer, passages=(), tool_calls=(), confirmations=(), trace=None):
    return {"answer": answer or "", "passages": list(passages), "tool_calls": list(tool_calls),
            "confirmations": list(confirmations), "tokens_in": usage.tokens_in, "tokens_out": usage.tokens_out,
            "cost": usage.cost, "llm_calls": usage.calls, "latency": timer.seconds, "trace": trace or []}


# ---------------------------------------------------------------- level 0
def level0(question, seed=None, **_):
    usage = Usage()
    with Timer() as t:
        msg = chat([{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": question}],
                   MODEL, usage, seed=seed)
    return _result(msg.content, usage, t)


# ---------------------------------------------------------------- level 1
def level1(question, seed=None, **_):
    usage = Usage()
    r = get_retriever()
    with Timer() as t:
        ids = r.search(question, TOP_K, "hybrid", usage)
        ctx = "\n\n".join(_fmt_passage(i + 1, r.chunks[c]) for i, c in enumerate(ids))
        user = f"Reference passages:\n\n{ctx}\n\n---\nQuestion: {question}"
        msg = chat([{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}],
                   MODEL, usage, seed=seed)
    return _result(msg.content, usage, t, passages=ids)


# ---------------------------------------------------------------- level 3 component
RERANK_PROMPT = """You rank rule passages by how useful they are to answer a question.
Question: {q}

Candidate passages:
{cands}

Return JSON {{"ranking": [ids]}} with the ids of the {k} most useful passages, best first."""


def rerank(query, ids, usage, k=TOP_K, seed=None):
    """LLM listwise reranking of retrieved candidates (written by hand)."""
    r = get_retriever()
    cands = "\n\n".join(f"<id {c}>\n{r.chunks[c]['text'][:700]}" for c in ids)
    msg = chat([{"role": "user", "content": RERANK_PROMPT.format(q=query, cands=cands, k=k)}],
               MODEL, usage, temperature=0, seed=seed, json_mode=True)
    try:
        ranked = [int(x) for x in json.loads(msg.content)["ranking"] if int(x) in ids]
    except Exception:  # noqa: BLE001  fall back to the retriever order
        ranked = []
    seen = list(dict.fromkeys(ranked))
    return (seen + [i for i in ids if i not in seen])[:k]


# ---------------------------------------------------------------- levels 2 and 3
def _agent(question, use_rerank, seed=None, char_dir=None, confirm=None, history=None):
    usage = Usage()
    r = get_retriever()
    store = CharacterStore(Path(char_dir or CHAR_DIR))
    confirm = confirm or (lambda action: False)
    rng = random.Random(seed)
    numbering: dict[int, int] = {}          # chunk id -> passage number shown to the model
    tool_calls, confirmations, trace = [], [], []

    def confirm_logged(action):
        ok = bool(confirm(action))
        confirmations.append({"action": action, "approved": ok})
        return ok

    def run_tool(name, args):
        if name == "search_rules":
            q = args.get("query", "")
            if use_rerank:
                ids = rerank(q, r.search(q, RERANK_POOL, "hybrid", usage), usage, seed=seed)
            else:
                ids = r.search(q, TOP_K, "hybrid", usage)
            for c in ids:
                numbering.setdefault(c, len(numbering) + 1)
            return "\n\n".join(_fmt_passage(numbering[c], r.chunks[c]) for c in ids)
        if name == "dice":
            return json.dumps(dice(args.get("expression", ""), rng))
        if name == "calculator":
            return json.dumps(calculator(args.get("expression", "")))
        if name == "get_character":
            return json.dumps(store.get(args.get("name", "")))
        if name == "update_character":
            return json.dumps(store.update(args.get("name", ""), args.get("field", ""), args.get("value"),
                                           confirm_logged))
        return json.dumps({"error": f"unknown tool {name}"})

    messages = [{"role": "system", "content": SYSTEM_PROMPT + "\nYou can use tools. Search the rules before "
                 "answering rules questions; use the character tools for player characters; use dice/calculator "
                 "for arithmetic."}]
    messages += history or []
    messages.append({"role": "user", "content": question})
    answer = None
    with Timer() as t:
        for step in range(MAX_AGENT_STEPS):
            last = step == MAX_AGENT_STEPS - 1
            msg = chat(messages, MODEL, usage, tools=None if last else TOOL_SCHEMAS, seed=seed)
            if not msg.tool_calls:
                answer = msg.content
                break
            messages.append({"role": "assistant", "content": msg.content,
                             "tool_calls": [tc.model_dump() for tc in msg.tool_calls]})
            for tc in msg.tool_calls:
                try:
                    args = json.loads(tc.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                out = run_tool(tc.function.name, args)
                tool_calls.append({"name": tc.function.name, "args": args})
                trace.append({"tool": tc.function.name, "args": args, "output": out[:4000]})
                messages.append({"role": "tool", "tool_call_id": tc.id, "content": out})
    passages = sorted(numbering, key=numbering.get)
    return _result(answer, usage, t, passages, tool_calls, confirmations, trace)


def level2(question, **kw):
    return _agent(question, use_rerank=False, **kw)


def level3(question, **kw):
    return _agent(question, use_rerank=True, **kw)


LEVELS = {0: level0, 1: level1, 2: level2, 3: level3}

CITE = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")


def cited_numbers(answer: str) -> list[int]:
    out = []
    for grp in CITE.findall(answer or ""):
        out += [int(x) for x in grp.split(",")]
    return sorted(set(out))
