"""Thin OpenAI wrapper that measures tokens, latency and cost of every call."""
import os
import time
from dataclasses import dataclass, field

from dotenv import load_dotenv
from openai import OpenAI

from .config import PRICES, ROOT, TEMPERATURE

load_dotenv(ROOT / ".env")
_client = None


def client() -> OpenAI:
    global _client
    if _client is None:
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY missing: copy .env.example to .env")
        _client = OpenAI(max_retries=5, timeout=120)
    return _client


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


def chat(messages, model, usage: Usage | None = None, tools=None, temperature=TEMPERATURE,
         seed=None, json_mode=False):
    kwargs = dict(model=model, messages=messages, temperature=temperature)
    if tools:
        kwargs["tools"] = tools
    if seed is not None:
        kwargs["seed"] = seed
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    resp = client().chat.completions.create(**kwargs)
    if usage is not None:
        usage.add(model, resp.usage.prompt_tokens, resp.usage.completion_tokens)
    return resp.choices[0].message


def embed(texts, model, usage: Usage | None = None, batch=256):
    out = []
    for i in range(0, len(texts), batch):
        resp = client().embeddings.create(model=model, input=texts[i:i + batch])
        if usage is not None:
            usage.add(model, resp.usage.prompt_tokens, 0)
        out.extend(d.embedding for d in resp.data)
    return out


class Timer:
    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *a):
        self.seconds = time.perf_counter() - self.t0
