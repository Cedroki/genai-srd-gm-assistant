"""Shared configuration: every level uses the same model, temperature and system prompt."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "data" / "corpus"
CHAR_DIR = ROOT / "data" / "characters"
TESTSET = ROOT / "data" / "testset.jsonl"
INDEX_DIR = ROOT / "cache" / "index"

MODEL = "gpt-4.1-mini"          # generator for levels 0-3
JUDGE_MODEL = "gpt-4.1"          # evaluation judge (different, stronger model)
EMBED_MODEL = "text-embedding-3-small"
TEMPERATURE = 0.3
TOP_K = 5                        # passages given to the model
RERANK_POOL = 20                 # level 3: candidates sent to the reranker
MAX_AGENT_STEPS = 8

# USD per 1M tokens (OpenAI public pricing, used to declare the API cost)
PRICES = {
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-4.1": (2.00, 8.00),
    "text-embedding-3-small": (0.02, 0.0),
}

SYSTEM_PROMPT = """You are a rules assistant for a tabletop role-playing game Game Master.
Your reference is the System Reference Document 5.1 (SRD 5.1) of the fifth edition of the world's most popular fantasy role-playing game.
Rules:
- Answer only with rules from the SRD 5.1. If the information is not in the reference material available to you, say clearly "I don't know" (je ne sais pas) instead of guessing.
- If the request is ambiguous (unclear spell, creature, weapon or character), ask a short clarifying question instead of answering.
- When numbered passages are provided, cite the passages you use with their number in brackets, e.g. [2].
- Be concise: give the answer first, then the justification. Answer in the user's language."""
