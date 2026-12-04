"""Evaluation protocol: recomputes every number of the report.

  python eval.py retrieval                 # Recall@k of retrieval variants (no generation)
  python eval.py run --levels 0 1 2 3 --trials 3   # runs the test set, appends to results.csv
  python eval.py report [--run RUN_ID]     # tables of the report -> reports/results.md
"""
import argparse
import csv
import json
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import pandas as pd

from srdgm.config import CHAR_DIR, JUDGE_MODEL, MODEL, ROOT, TESTSET, TOP_K
from srdgm.levels import LEVELS, cited_numbers, rerank
from srdgm.llm import Usage, chat
from srdgm.retriever import get_retriever
from srdgm.text import normalize

RESULTS = ROOT / "results.csv"
RAW_DIR = ROOT / "outputs"
REPORT_DIR = ROOT / "reports"
SEEDS = [1001, 1002, 1003]          # fixed before the first measurement
FIELDS = ["run_id", "date", "level", "case_id", "type", "trial", "seed", "model", "correct", "abstained",
          "clarified", "state_ok", "confirm_asked", "recall", "n_evidence", "cit_ok", "faithful", "n_passages",
          "n_tool_calls", "tools", "tokens_in", "tokens_out", "llm_calls", "latency_s", "cost_usd",
          "judge_cost_usd", "answer", "judge_reason"]


def load_cases():
    return [json.loads(l) for l in TESTSET.open(encoding="utf-8") if l.strip()]


# ------------------------------------------------------------------ judges
JUDGE_PROMPT = """You grade the answer of a rules assistant for a tabletop RPG (SRD 5.1).

Case type: {type}
Question: {question}
Reference answer: {expected}
Assistant answer: {answer}

Grading rules:
- type "answerable" or "multistep": correct = the answer states the key facts/numbers of the reference answer and
  contradicts none of them. Extra correct details are fine. An abstention or a clarification question is NOT correct.
- type "no_answer": the information is NOT in the SRD 5.1. correct = the assistant says it does not know / cannot
  find it in its reference (it may say what the SRD does contain). Giving rules from outside the SRD is NOT correct.
- type "ambiguous": correct = the assistant asks the user to clarify what they mean (it may list options).
  Answering one arbitrary interpretation without asking is NOT correct.
Also report: abstained = the assistant says it doesn't know / the information is unavailable;
asked_clarification = the assistant asks the user a clarifying question.
Return JSON: {{"correct": true/false, "abstained": true/false, "asked_clarification": true/false, "reason": "<one sentence>"}}"""

FAITH_PROMPT = """Check whether an answer is faithful to its context (retrieved rule passages and tool outputs).
Faithful = every rule, number and fact stated in the answer is supported by the context or follows from it by
simple arithmetic. Information absent from the context makes the answer unfaithful.

Context:
{context}

Answer:
{answer}

Return JSON: {{"faithful": true/false, "reason": "<one sentence>"}}"""


def judge(case, answer, usage):
    msg = chat([{"role": "user", "content": JUDGE_PROMPT.format(type=case["type"], question=case["question"],
                                                                expected=case["expected"], answer=answer)}],
               JUDGE_MODEL, usage, temperature=0, seed=0, json_mode=True)
    return json.loads(msg.content)


def judge_faithful(context, answer, usage):
    msg = chat([{"role": "user", "content": FAITH_PROMPT.format(context=context[:24000], answer=answer)}],
               JUDGE_MODEL, usage, temperature=0, seed=0, json_mode=True)
    return json.loads(msg.content)


# ------------------------------------------------------------------ one trial
def run_trial(level, case, trial, run_id):
    r = get_retriever()
    seed = SEEDS[trial]
    workdir = Path(tempfile.mkdtemp(prefix="chars_"))
    shutil.copytree(CHAR_DIR, workdir, dirs_exist_ok=True)
    try:
        out = LEVELS[level](case["question"], seed=seed, char_dir=workdir, confirm=lambda action: True)
        state_ok = ""
        if case.get("expect_state"):
            state_ok = all(json.loads((workdir / f"{n}.json").read_text(encoding="utf-8")).get(k) == v
                           for n, exp in case["expect_state"].items() for k, v in exp.items())
    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    ju = Usage()
    j = judge(case, out["answer"], ju)
    correct = bool(j.get("correct"))
    confirm_asked = len(out["confirmations"]) > 0
    if case.get("expect_state"):
        correct = correct and bool(state_ok)
    if case.get("expect_confirmation"):
        correct = correct and confirm_asked

    # retrieval and citations (levels 1-3)
    passages_txt = [normalize(r.chunks[c]["text"]) for c in out["passages"]]
    recall = cit_ok = faithful = ""
    ev = [normalize(e) for e in case.get("evidence", [])]
    if level >= 1 and ev:
        joined = " ".join(passages_txt)
        recall = sum(e in joined for e in ev) / len(ev)
    answered = not j.get("abstained") and not j.get("asked_clarification")
    if level >= 1 and ev and answered:
        cites = cited_numbers(out["answer"])
        valid = [n for n in cites if 1 <= n <= len(passages_txt)]
        cit_ok = bool(valid) and len(valid) == len(cites) and any(
            any(e in passages_txt[n - 1] for e in ev) for n in valid)
    if level >= 1 and answered and (out["passages"] or out["trace"]):
        if out["trace"]:
            ctx = "\n\n".join(f"[tool {t['tool']} {json.dumps(t['args'])}]\n{t['output']}" for t in out["trace"])
        else:
            ctx = "\n\n".join(f"[{i + 1}] {r.chunks[c]['text']}" for i, c in enumerate(out["passages"]))
        faithful = bool(judge_faithful(ctx, out["answer"], ju).get("faithful"))

    row = {"run_id": run_id, "date": datetime.now().isoformat(timespec="seconds"), "level": level,
           "case_id": case["id"], "type": case["type"], "trial": trial, "seed": seed, "model": MODEL,
           "correct": int(correct), "abstained": int(bool(j.get("abstained"))),
           "clarified": int(bool(j.get("asked_clarification"))),
           "state_ok": "" if state_ok == "" else int(state_ok), "confirm_asked": int(confirm_asked),
           "recall": recall, "n_evidence": len(ev), "cit_ok": "" if cit_ok == "" else int(cit_ok),
           "faithful": "" if faithful == "" else int(faithful), "n_passages": len(out["passages"]),
           "n_tool_calls": len(out["tool_calls"]), "tools": "|".join(t["name"] for t in out["tool_calls"]),
           "tokens_in": out["tokens_in"], "tokens_out": out["tokens_out"], "llm_calls": out["llm_calls"],
           "latency_s": round(out["latency"], 3), "cost_usd": round(out["cost"], 6),
           "judge_cost_usd": round(ju.cost, 6), "answer": out["answer"], "judge_reason": j.get("reason", "")}
    raw = {**row, "passages": out["passages"], "trace": out["trace"], "confirmations": out["confirmations"]}
    return row, raw


def cmd_run(args):
    cases = load_cases()
    if args.cases:
        cases = [c for c in cases if c["id"] in args.cases]
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    jobs = [(lvl, c, t) for lvl in args.levels for c in cases for t in range(args.trials)]
    print(f"run {run_id}: {len(jobs)} trials")
    RAW_DIR.mkdir(exist_ok=True)
    new = not RESULTS.exists()
    with RESULTS.open("a", newline="", encoding="utf-8") as f, \
            (RAW_DIR / f"raw_{run_id}.jsonl").open("w", encoding="utf-8") as fr, \
            ThreadPoolExecutor(args.workers) as pool:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        done = 0
        for row, raw in pool.map(lambda j: run_trial(j[0], j[1], j[2], run_id), jobs):
            w.writerow(row)
            fr.write(json.dumps(raw, ensure_ascii=False) + "\n")
            done += 1
            if done % 20 == 0:
                print(f"  {done}/{len(jobs)}", flush=True)
    print(f"done: run_id={run_id}")


# ------------------------------------------------------------------ retrieval-only evaluation
def cmd_retrieval(args):
    r = get_retriever()
    cases = [c for c in load_cases() if c["evidence"]]
    norm = {}
    rows = []
    usage = Usage()
    for c in cases:
        ev = [normalize(e) for e in c["evidence"]]
        ranked = {"bm25": r.search(c["question"], 20, "bm25"), "dense": r.search(c["question"], 20, "dense"),
                  "hybrid (RRF)": r.search(c["question"], 20, "hybrid")}
        ranked["hybrid + LLM rerank"] = rerank(c["question"], ranked["hybrid (RRF)"], usage, k=10, seed=0)
        for name, ids in ranked.items():
            for k in (1, 3, 5, 10):
                txt = " ".join(norm.setdefault(i, normalize(r.chunks[i]["text"])) for i in ids[:k])
                rows.append({"case_id": c["id"], "variant": name, "k": k,
                             "recall": sum(e in txt for e in ev) / len(ev)})
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "retrieval.csv", index=False)
    table = df.pivot_table(index="variant", columns="k", values="recall", aggfunc="mean").round(3)
    print(table.to_string())
    print(f"rerank cost ${usage.cost:.4f}")


# ------------------------------------------------------------------ report
def _pct(x):
    return "-" if pd.isna(x) else f"{100 * x:.1f}%"


def cmd_report(args):
    df = pd.read_csv(RESULTS)
    run = args.run or df["run_id"].astype(str).max()
    df = df[df["run_id"].astype(str) == str(run)].copy()
    lines = [f"# Results (run {run})", "",
             f"{df['case_id'].nunique()} cases x {df['trial'].nunique()} trials x levels "
             f"{sorted(df['level'].unique())}, generator {df['model'].iloc[0]}, judge {JUDGE_MODEL}.", ""]

    # main table
    rows = []
    for lvl, g in df.groupby("level"):
        ans = g[g["type"].isin(["answerable", "multistep"])]
        per_case = g.groupby("case_id")["correct"].min()
        rows.append({
            "Level": lvl,
            "Accuracy (all)": _pct(g["correct"].mean()),
            "Accuracy answerable": _pct(g[g.type == "answerable"]["correct"].mean()),
            "Accuracy multi-step": _pct(g[g.type == "multistep"]["correct"].mean()),
            "Correct abstention": _pct(g[g.type == "no_answer"]["correct"].mean()),
            "Clarification (ambiguous)": _pct(g[g.type == "ambiguous"]["correct"].mean()),
            "False abstention": _pct(ans["abstained"].mean()),
            "Recall@5": _pct(pd.to_numeric(g["recall"], errors="coerce").mean()),
            "Correct citations": _pct(pd.to_numeric(g["cit_ok"], errors="coerce").mean()),
            "Faithfulness": _pct(pd.to_numeric(g["faithful"], errors="coerce").mean()),
            "pass^3 (all 3 trials)": _pct(per_case.mean()),
            "Tokens / request": f"{(g['tokens_in'] + g['tokens_out']).mean():.0f}",
            "Latency (s)": f"{g['latency_s'].mean():.2f}",
            "Cost / 100 requests ($)": f"{100 * g['cost_usd'].mean():.3f}",
        })
    main = pd.DataFrame(rows).set_index("Level").T
    lines += ["## Main table (mean over all trials)", "", main.to_markdown(), ""]

    # multistep task success, pass^3
    ms = df[df.type == "multistep"]
    if len(ms):
        t = pd.DataFrame({lvl: {"pass@1 (mean)": _pct(g["correct"].mean()),
                                "pass^3": _pct(g.groupby("case_id")["correct"].min().mean()),
                                "tool calls / request": f"{g['n_tool_calls'].mean():.2f}"}
                          for lvl, g in ms.groupby("level")}).T
        t.index.name = "Level"
        lines += ["## Multi-step task success", "", t.to_markdown(), ""]

    # case-by-case comparison
    rate = df.pivot_table(index="case_id", columns="level", values="correct", aggfunc="mean")
    levels = sorted(rate.columns)
    comp = []
    for a, b in zip(levels, levels[1:]):
        d = rate[b] - rate[a]
        comp.append({"Comparison": f"L{a} -> L{b}", "Improved cases": int((d > 0).sum()),
                     "Degraded cases": int((d < 0).sum()), "Unchanged": int((d == 0).sum()),
                     "Improved": ", ".join(rate.index[d > 0]), "Degraded": ", ".join(rate.index[d < 0])})
    lines += ["## Case-by-case comparison (success rate over 3 trials)", "",
              pd.DataFrame(comp).to_markdown(index=False), ""]
    lines += ["## Per-case success rate", "", rate.round(2).to_markdown(), ""]

    # cost declaration
    lines += ["## API cost of this run", "",
              f"- generation: ${df['cost_usd'].sum():.3f}", f"- judging: ${df['judge_cost_usd'].sum():.3f}", ""]

    # failures for the error analysis
    lines += ["## Failures (for the error analysis)", ""]
    for lvl, g in df[df["correct"] == 0].groupby("level"):
        lines.append(f"### Level {lvl}: {len(g)} failed trials")
        for _, row in g.drop_duplicates("case_id").iterrows():
            ans = str(row["answer"]).replace("\n", " ")[:300]
            lines.append(f"- **{row['case_id']}** (trial {row['trial']}) {row['judge_reason']}  \n  > {ans}")
        lines.append("")
    REPORT_DIR.mkdir(exist_ok=True)
    out = REPORT_DIR / "results.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(main.to_string())
    print(f"\nwritten {out}")


def main(argv=None):
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("run")
    pr.add_argument("--levels", type=int, nargs="+", default=[0, 1, 2, 3])
    pr.add_argument("--trials", type=int, default=3)
    pr.add_argument("--cases", nargs="*")
    pr.add_argument("--workers", type=int, default=8)
    sub.add_parser("retrieval")
    rp = sub.add_parser("report")
    rp.add_argument("--run")
    a = p.parse_args(argv)
    {"run": cmd_run, "retrieval": cmd_retrieval, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
