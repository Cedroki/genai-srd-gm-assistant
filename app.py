"""Interactive demo: ask the same question to any level.

  python app.py            # level 3 by default
  python app.py --level 1
Commands inside the chat: /level N to switch level, /help, /quit to leave.
Character sheets are modified in data/characters/ only after you type 'y'.
"""
import argparse
import sys

from srdgm.levels import LEVELS


def confirm(action: str) -> bool:
    ans = input(f"\n  ⚠ Irreversible action: {action}\n  Confirm? [y/N] ").strip().lower()
    return ans in ("y", "yes", "o", "oui")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--level", type=int, default=3, choices=[0, 1, 2, 3])
    level = p.parse_args().level
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"SRD 5.1 Game Master assistant - level {level}. /level N to switch, /quit to leave.")
    history = []
    while True:
        try:
            q = input(f"\n[L{level}] > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q:
            continue
        if q == "/quit":
            break
        if q == "/help":
            print("/level N  switch level (0-3)
/help     show this help
/quit     leave")
            continue
        if q.startswith("/level"):
            parts = q.split()
            if len(parts) != 2 or not parts[1].isdigit() or int(parts[1]) not in LEVELS:
                print("usage: /level N  (N between 0 and 3)")
                continue
            level = int(parts[1])
            history = []
            print(f"switched to level {level}")
            continue
        kw = {"confirm": confirm}
        if level >= 2:
            kw["history"] = history[-6:]
        out = LEVELS[level](q, **kw)
        print("\n" + out["answer"])
        for t in out["tool_calls"]:
            print(f"  · tool {t['name']}({t['args']})")
        print(f"  [{out['tokens_in'] + out['tokens_out']} tokens, {out['latency']:.1f}s, ${out['cost']:.4f}]")
        history += [{"role": "user", "content": q}, {"role": "assistant", "content": out["answer"]}]


if __name__ == "__main__":
    main()
