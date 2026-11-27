"""Conservative extraction from METMalaysia's unstructured bulletin fields."""

import re


_SECTION = re.compile(
    r"(?=^[ \t]*(?:SECTION\s+[A-Z]\s*:|SEKSYEN\s+[A-Z]\s*:|\d+[.)]\s+))",
    re.IGNORECASE | re.MULTILINE,
)
_AREA = re.compile(
    r"\b(?:(?:over|in|across)\s+(?:the\s+)?"
    r"(?:(?P<water>waters?)\s+(?:of|off)\s+|(?:states?\s+of|following\s+areas)\s*:?\s*)?"
    r"|(?:di\s+)?(?P<perairan>perairan)\s+|di\s+(?:negeri|kawasan)\s+)"
    r"(?P<areas>[^\n]+?)(?=\s+(?:until|from|between|sehingga|bermula|mulai)\b|(?<!\b[A-Z])[.!?](?:\s|$)|\n|$)",
    re.IGNORECASE,
)
_CONDITION = re.compile(
    r"\b(?:expected|forecast|dijangka)\b[^\n.]{0,90}?"
    r"(?=(?:\b(?:over|in|across|di)\s|\bperairan\s))",
    re.IGNORECASE,
)
_PERIOD = re.compile(
    r"\b(?P<label>until|from|between|sehingga|bermula|mulai)\s+"
    r"(?P<value>[^\n]+?)(?=\.\s|\.$|\n|$)",
    re.IGNORECASE,
)
_DATE = re.compile(
    r"\b(?:\d{1,2}\s+[A-Za-z]+\s+\d{4}|\d{4}-\d{2}-\d{2}|"
    r"\d{1,2}:\d{2}(?:\s*(?:am|pm|pagi|petang|malam))?)\b",
    re.IGNORECASE,
)
_NUMBER = r"\d+(?:\.\d+)?"
_AMOUNT = (
    rf"(?:(?:up to|exceeding|over|above|upwards of|more than|less than|under|"
    rf"between|melebihi|mencapai|sehingga|kurang daripada)\s+)?{_NUMBER}"
    rf"(?:\s*(?:[-–—]|to|and|hingga|dan)\s*{_NUMBER})?"
)
_METRICS = (
    ("Wind speed", rf"\b({_AMOUNT}\s*(?:kmph|km/h|km\s*/\s*j|kmsj|kph|knots?))\b"),
    ("Wave height", rf"\b(?:waves?|wave height|ombak|gelombang)(?:\s+(?:height|heights|of|reaching))?\s+({_AMOUNT}\s*(?:metres?|meters?|m))\b"),
    ("Rainfall", rf"\b((?:between\s+{_NUMBER}\s*mm\s+and\s+{_NUMBER}|{_AMOUNT})"
                 r"\s*mm\b(?:\s*(?:/\s*(?:h|hr|hour)|per hour|"
                 r"(?:within|in|over|dalam(?: tempoh)?)\s+\d+\s*(?:hours?|jam))\b)?)"),
)
_IMPACT = re.compile(
    r"\b(?:dangerous to|may cause|may lead to|berbahaya kepada|boleh menyebabkan)\s+[^\n]+?"
    r"(?=\.\s|\.$|\n|$)",
    re.IGNORECASE,
)


def extract_warning_sections(body, *, marine=False, areas=None):
    """Keep measurements, location qualifiers and dates within their own sections."""
    sections = []
    scope = ""
    explicitly_sectioned = bool(_SECTION.search(body))
    for block in _SECTION.split(body):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        if re.match(r"^(?:SECTION|SEKSYEN)\s+[A-Z]\s*:", lines[0], re.I):
            scope = lines.pop(0)
        title = ""
        if lines and re.match(r"^\d+[.)]\s+", lines[0]):
            title = re.sub(r"^\d+[.)]\s+", "", lines.pop(0))
        # Some issues repeat the forecast clause without a numbered heading.
        groups = [[]]
        for line in lines:
            if _CONDITION.search(line) and any(_CONDITION.search(part) for part in groups[-1]):
                groups.append([])
            groups[-1].append(line)
        for group in groups:
            section = _extract_section(group, title, scope, marine)
            if any(section[key] for key in ("areas", "period", "metrics", "impact")) or (title and explicitly_sectioned):
                sections.append(section)
    if areas and not explicitly_sectioned and len(sections) <= 1:
        if not sections:
            sections.append(_extract_section([], "", "", marine))
        sections[0]["areas"] = areas
    return sections


def _extract_section(lines, title, scope, marine):
    text = "\n".join(lines)
    metrics = [
        {"label": label, "value": value}
        for label, pattern in _METRICS
        for value in dict.fromkeys(re.findall(pattern, text, re.I))
    ]
    areas = []
    for line in lines:
        condition = _CONDITION.search(line)
        # Marine names must come from an explicitly marine location clause.
        clause = _AREA.match(line, condition.end()) if condition else None
        if not clause:
            continue
        water = clause["water"] or clause["perairan"]
        if marine and not water:
            continue
        for area in re.split(r"\s*[•●▪;]\s*|,\s*(?![^()]*\))", clause["areas"]):
            area = area.strip(" .:")
            if area:
                areas.append(f"Waters of {area}" if water else area)
    periods = [
        f"{match['label'].capitalize()} {match['value']}"
        for match in _PERIOD.finditer(text)
        if _DATE.search(match["value"])
    ]
    impacts = [match[0] for match in _IMPACT.finditer(text)]
    return {
        "title": title,
        "scope": scope,
        "areas": list(dict.fromkeys(areas)),
        "period": " · ".join(dict.fromkeys(periods)),
        "metrics": metrics,
        "impact": next((part for part in impacts if part.lower().startswith(("dangerous", "berbahaya"))),
                       impacts[0] if impacts else ""),
    }
