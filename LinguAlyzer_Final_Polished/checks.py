"""Rule-based checks and scoring used by the analyzer. Standard library only, so they
can be tested without loading the embedding model."""
import re
from collections.abc import Callable

TAG = re.compile(r"<[^<>]+>")
_INDIC = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def strip_tags(text: str) -> str:
    """Remove inline markup such as <g id="1"> or <x id="2"/> (from XLIFF files)."""
    return re.sub(r"\s+", " ", TAG.sub(" ", text)).strip()


def normalize_digits(text: str) -> str:
    """Arabic-Indic (٠-٩) and Persian (۰-۹) digits to 0-9."""
    return text.translate(_INDIC)


def arabic_ratio(text: str) -> float:
    """Share of letters that are Arabic (0.0–1.0); 0.0 for empty/non-letter text."""
    text = strip_tags(text)
    if not text:
        return 0.0
    arabic_chars = len(re.findall(r"[؀-ۿ]", text))
    letters = len(re.findall(r"[A-Za-z؀-ۿ]", text))
    return arabic_chars / letters if letters else 0.0


def length_ratio(source: str, target: str) -> float:
    """Target/source character-length ratio, ignoring inline markup."""
    return len(strip_tags(target)) / max(len(strip_tags(source)), 1)


def extract_placeholders(text: str) -> list[str]:
    """Sorted placeholder tokens ({name}, %s, ${var}, <tag>); duplicates are kept."""
    patterns = [r"\{[^{}]+\}", r"%[sdif]", r"\$\{[^{}]+\}", r"<[^<>]+>"]
    out: list[str] = []
    for p in patterns:
        out.extend(re.findall(p, text))
    return sorted(out)


def extract_numbers(text: str) -> list[str]:
    """Sorted numbers in the text, with Arabic-Indic/Persian digits normalized to 0-9."""
    return sorted(re.findall(r"\d+(?:[.,]\d+)?", normalize_digits(strip_tags(text))))


def terminology_score(
    source: str, target: str, glossary: dict[str, str]
) -> tuple[float, list[tuple[str, str]], list[tuple[str, str]]]:
    """Share of glossary terms present in the source that use the approved Arabic term.

    Returns (score, matched, missed); score is 1.0 when no glossary term appears
    in the source.
    """
    matched: list[tuple[str, str]] = []
    missed: list[tuple[str, str]] = []
    s = source.lower()
    for en, ar in glossary.items():
        if en.lower() in s:
            (matched if ar in target else missed).append((en, ar))
    total = len(matched) + len(missed)
    return (1.0 if total == 0 else len(matched) / total), matched, missed


def consistency_score(source: str, target: str, extractor: Callable[[str], list[str]]) -> float:
    """1.0 when the extractor finds identical tokens in source and target, else 0.0."""
    return 1.0 if extractor(source) == extractor(target) else 0.0


def score_total(
    semantic: float,
    terminology: float,
    arabic: float,
    length: float,
    placeholders: float,
    numbers: float,
) -> int:
    """Weighted overall quality score (0–100) from the six component scores."""
    length_component = 1.0 if 0.55 <= length <= 1.8 else 0.6
    return round(100 * (
        semantic * .50 +
        terminology * .18 +
        arabic * .10 +
        length_component * .07 +
        placeholders * .08 +
        numbers * .07
    ))


def parse_glossary(text: str) -> dict[str, str]:
    """Parse 'english = arabic' lines into a glossary dict, skipping malformed lines."""
    g: dict[str, str] = {}
    for line in text.splitlines():
        if "=" in line:
            a, b = line.split("=", 1)
            if a.strip() and b.strip():
                g[a.strip()] = b.strip()
    return g
