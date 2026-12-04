"""Text helpers shared by indexing and evaluation."""
import re

_MD = re.compile(r"[*_`#>|\u00ad]")
_WS = re.compile(r"\s+")


def normalize(s: str) -> str:
    """Lowercase, drop markdown symbols, unify quotes/dashes, collapse whitespace."""
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u2013", "-").replace("\u2014", "-")
    s = _MD.sub(" ", s.lower())
    return _WS.sub(" ", s).strip()


_TOKEN = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
STOPWORDS = set("""a an the of to in on at for by with and or is are was were be been it its this that
these those as from can you your what which who how does do did if than then so not no into up
about any each per i my me we our their they them he she his her has have had will would should
there when where why all also may""".split())


def tokenize(s: str) -> list[str]:
    toks = _TOKEN.findall(normalize(s))
    out = []
    for t in toks:
        if t in STOPWORDS:
            continue
        # light plural stemming
        if len(t) > 4 and t.endswith("ies"):
            t = t[:-3] + "y"
        elif len(t) > 3 and t.endswith("s") and not t.endswith("ss"):
            t = t[:-1]
        out.append(t)
    return out
