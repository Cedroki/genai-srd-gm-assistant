"""Agent tools: rules search, dice statistics, calculator, character sheets (read / update)."""
import ast
import json
import operator
import random
import re
from pathlib import Path

DICE = re.compile(r"([+-]?)\s*(?:(\d*)d(\d+)|(\d+(?:\.\d+)?))", re.I)


def dice(expression: str, rng: random.Random | None = None) -> dict:
    """Statistics of a dice expression like '2d6+3' or '10d6' (average, min, max, one roll)."""
    expr = expression.replace(" ", "")
    if not expr or not re.fullmatch(r"([+-]?(\d*d\d+|\d+(\.\d+)?))+", expr, re.I):
        return {"error": f"invalid dice expression: {expression}"}
    rng = rng or random.Random()
    avg = lo = hi = roll = 0.0
    for sign, n, faces, const in DICE.findall(expr):
        s = -1 if sign == "-" else 1
        if faces:
            n, f = int(n or 1), int(faces)
            if n > 1000:
                return {"error": "too many dice"}
            a, mn, mx = n * (f + 1) / 2, n, n * f
            r = sum(rng.randint(1, f) for _ in range(n))
        else:
            a = mn = mx = r = float(const)
        avg += s * a
        roll += s * r
        lo += s * (mn if s > 0 else mx)
        hi += s * (mx if s > 0 else mn)
    return {"expression": expression, "average": avg, "min": lo, "max": hi, "example_roll": roll}


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow,
        ast.USub: operator.neg, ast.UAdd: operator.pos}


def calculator(expression: str) -> dict:
    """Safe arithmetic evaluation (no names, no calls)."""
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        raise ValueError("unsupported expression")
    try:
        return {"expression": expression, "result": ev(ast.parse(expression, mode="eval").body)}
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)}


class CharacterStore:
    """Character sheets stored as JSON files. Writes are irreversible and need confirmation."""
    EDITABLE = {"hp_current", "gold", "exhaustion", "conditions"}

    def __init__(self, folder: Path):
        self.folder = Path(folder)

    def names(self):
        return sorted(p.stem for p in self.folder.glob("*.json"))

    def _path(self, name):
        return self.folder / f"{name.strip().lower()}.json"

    def get(self, name: str) -> dict:
        p = self._path(name)
        if not p.exists():
            return {"error": f"no character named {name}", "available": self.names()}
        return json.loads(p.read_text(encoding="utf-8"))

    def update(self, name: str, field: str, value, confirm) -> dict:
        sheet = self.get(name)
        if "error" in sheet:
            return sheet
        if field not in self.EDITABLE:
            return {"error": f"field {field} is not editable", "editable": sorted(self.EDITABLE)}
        if field in ("hp_current", "gold", "exhaustion"):
            try:
                value = int(float(value))
            except (TypeError, ValueError):
                return {"error": f"{field} must be a number"}
            if field == "hp_current":
                value = max(0, min(value, sheet["hp_max"]))
        elif isinstance(value, str):
            value = [v.strip() for v in value.split(",") if v.strip()]
        action = f"Set {sheet['name']}.{field}: {sheet.get(field)!r} -> {value!r}"
        if not confirm(action):
            return {"status": "cancelled", "detail": "The user declined the change. Nothing was written."}
        sheet[field] = value
        self._path(name).write_text(json.dumps(sheet, indent=2, ensure_ascii=False), encoding="utf-8")
        return {"status": "saved", "detail": action}


TOOL_SCHEMAS = [
    {"type": "function", "function": {
        "name": "search_rules",
        "description": "Search the SRD 5.1 rules (spells, classes, equipment, monsters, conditions, magic items). "
                       "Returns numbered passages to cite as [n]. Use several searches for multi-part questions.",
        "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {
        "name": "dice",
        "description": "Average, minimum, maximum and one random roll of a dice expression such as '2d6+3' or '10d6'.",
        "parameters": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]}}},
    {"type": "function", "function": {
        "name": "calculator",
        "description": "Evaluate an arithmetic expression, e.g. '8 + 3 + 4' or '1500 - 120'.",
        "parameters": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]}}},
    {"type": "function", "function": {
        "name": "get_character",
        "description": "Read a player character sheet (abilities, level, HP, AC, gold, spells...). "
                       "Available characters: Garrick, Elara.",
        "parameters": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}}},
    {"type": "function", "function": {
        "name": "update_character",
        "description": "Modify a character sheet (irreversible; the user is asked to confirm). "
                       "Editable fields: hp_current, gold, exhaustion, conditions (comma-separated). Give the NEW value.",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string"},
            "field": {"type": "string", "enum": ["hp_current", "gold", "exhaustion", "conditions"]},
            "value": {"type": "string", "description": "new value of the field"}},
            "required": ["name", "field", "value"]}}},
]
