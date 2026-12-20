"""Minimal OpenAI client (plain HTTPS, standard library only) that measures tokens, latency and cost.

The official `openai` package is not used: it loads a compiled extension (jiter) that some Windows
application-control policies block. Only two endpoints are needed: chat completions and embeddings.
"""
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from types import SimpleNamespace

from dotenv import load_dotenv

from .config import PRICES, ROOT, TEMPERATURE

load_dotenv(ROOT / ".env")
API_URL = "https://api.openai.com/v1"


def _post(path: str, payload: dict, retries: int = 5) -> dict:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY missing: copy .env.example to .env")
    body = json.dumps(payload).encode("utf-8")
    for attempt in range(retries + 1):
        req = urllib.request.Request(f"{API_URL}/{path}", data=body, method="POST",
                                     headers={"Authorization": f"Bearer {key}",
                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "ignore")
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"OpenAI API error {e.code}: {detail}") from None
        except (urllib.error.URLError, TimeoutError):
            if attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise


@dataclass
class Usage:
    """Accumulates the cost of one request (all LLM calls it triggers)."""
    tokens_in: int = 0
    tokens_out: int = 0
    cost: float = 0.0
    calls: int = 0
    by_model: dict = field(default_factory=dict)

    def add(self, model: str, tin: int, tout: int):
        pin, pout = PRICES.get(model, (0, 0))
        self.tokens_in += tin
        self.tokens_out += tout
        self.calls += 1
        self.cost += tin / 1e6 * pin + tout / 1e6 * pout
        self.by_model[model] = self.by_model.get(model, 0) + tin + tout


class _ToolCall(SimpleNamespace):
    def model_dump(self):
        return {"id": self.id, "type": "function",
                "function": {"name": self.function.name, "arguments": self.function.arguments}}


def chat(messages, model, usage: Usage | None = None, tools=None, temperature=TEMPERATURE,
         seed=None, json_mode=False):
    """Returns the assistant message with .content and .tool_calls (None when there are none)."""
    payload = dict(model=model, messages=messages, temperature=temperature)
    if tools:
        payload["tools"] = tools
    if seed is not None:
        payload["seed"] = seed
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    data = _post("chat/completions", payload)
    if usage is not None:
        usage.add(model, data["usage"]["prompt_tokens"], data["usage"]["completion_tokens"])
    m = data["choices"][0]["message"]
    calls = [_ToolCall(id=tc["id"], function=SimpleNamespace(**tc["function"]))
             for tc in m.get("tool_calls") or []]
    return SimpleNamespace(content=m.get("content"), tool_calls=calls or None)


def embed(texts, model, usage: Usage | None = None, batch=256):
    out = []
    for i in range(0, len(texts), batch):
        data = _post("embeddings", {"model": model, "input": texts[i:i + batch]})
        if usage is not None:
            usage.add(model, data["usage"]["prompt_tokens"], 0)
        out.extend(d["embedding"] for d in sorted(data["data"], key=lambda d: d["index"]))
    return out


class Timer:
    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *a):
        self.seconds = time.perf_counter() - self.t0
