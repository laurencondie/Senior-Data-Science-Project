"""Parse CDC BRFSS HTML codebook into variable metadata."""
from pathlib import Path
import re
from bs4 import BeautifulSoup


def _between(text, start, end=None):
    pattern = re.escape(start) + r"\s*(.*?)" + (r"(?=" + re.escape(end) + r")" if end else r"$")
    match = re.search(pattern, text, re.S | re.I)
    return match.group(1).strip() if match else ""


def parse_codebook(html_path):
    html = Path(html_path).read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    records = {}
    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        if not rows:
            continue
        header = rows[0].get_text(" ", strip=True).replace("\u200c", "").replace("ﬁ", "fi")
        match = re.search(r"SAS Variable Name:\s*([A-Z0-9_]+)", header)
        if not match:
            continue
        variable = match.group(1)
        record = records.setdefault(variable, {
            "variable": variable, "label": "", "section": "", "question": "",
            "prologue": "", "value_labels": {}, "year": 2025,
        })
        record["label"] = record["label"] or _between(header, "Label:", "Section Name:")
        record["section"] = record["section"] or (
            _between(header, "Section Name:", "Section Number:")
            or _between(header, "Section Name:", "Module Number:")
        )
        record["question"] = record["question"] or _between(header, "Question:")
        record["prologue"] = record["prologue"] or _between(header, "Question Prologue:", "Question:")
        for row in rows[2:]:
            cells = [cell.get_text(" ", strip=True).replace("\u200c", "").strip()
                     for cell in row.find_all("td", recursive=False)]
            if len(cells) < 2:
                continue
            code, label = cells[:2]
            if not code or code.lower() in {"value", "total"} or code == "HIDDEN":
                continue
            label = re.split(r"\s+Notes:\s*", label, maxsplit=1)[0].strip()
            if label and code not in record["value_labels"]:
                record["value_labels"][code] = label
    return records
