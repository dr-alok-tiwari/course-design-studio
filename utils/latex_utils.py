"""Small LaTeX utilities used by Course Design and Development Studio."""
from __future__ import annotations

from typing import Iterable, Mapping, Any

LATEX_REPLACEMENTS = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def tex(value: Any) -> str:
    """Escape a value for safe LaTeX insertion while preserving simple line breaks."""
    if value is None:
        return ""
    text = str(value)
    for old, new in LATEX_REPLACEMENTS.items():
        text = text.replace(old, new)
    text = text.replace("\n", r"\\ ")
    return text


def itemize(items: Iterable[Any]) -> str:
    cleaned = [tex(x) for x in items if str(x).strip()]
    if not cleaned:
        return r"\begin{itemize}\item To be specified.\end{itemize}"
    return "\n".join([r"\begin{itemize}"] + [fr"  \item {x}" for x in cleaned] + [r"\end{itemize}"])


def latex_table_rows(rows: Iterable[Iterable[Any]]) -> str:
    return "\n".join(" & ".join(tex(c) for c in row) + r" \\ \hline" for row in rows)


def split_lines(text: str) -> list[str]:
    return [x.strip() for x in str(text or "").replace(";", "\n").splitlines() if x.strip()]


def normalize_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    return split_lines(str(value or ""))


def safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(float(value))
    except Exception:
        return default


def percent(value: Any) -> str:
    s = str(value).strip()
    if not s:
        return "0\\%"
    if "%" in s:
        return tex(s)
    return tex(s) + r"\%"
