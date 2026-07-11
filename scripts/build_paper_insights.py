from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".paper-tools"))
import fitz  # type: ignore  # noqa: E402

CACHE = ROOT / ".paper-cache"
FIGURES = ROOT / "img_cs" / "paper_figures"
OUTPUT = ROOT / "img_cs" / "paper_insights.json"

MANUAL_SUMMARIES = {
    "Break to Adapt: Knowledge-Based Updates of Breaking Dependencies in JavaScript": "The paper studies how JavaScript libraries document breaking changes and finds that 83.8% maintain records, though these records are often fragmented or vague. It introduces BDUpdater, an agent-based framework that mines and structures this knowledge to locate affected client code and guide LLM-based migrations; evaluation on 13 libraries and 84 clients reports semantically equivalent repairs for 90.5% of breaking updates at about $0.05 per client.",
    "Doctor: Optimizing Container Rebuild Efficiency by Instruction Re-Orchestration": "Doctor reorders Dockerfile instructions using dependency analysis, historical modification frequency, and weighted topological sorting so frequently changed steps invalidate less cached work. Across 2,000 GitHub repositories, it improves 92.75% of Dockerfiles and reduces rebuild time by 26.5% on average while preserving functional similarity in 86.2% of cases.",
    "Mitigating Persistence of Open-Source Vulnerabilities in Maven Ecosystem": "This work traces ecosystem-wide vulnerability persistence to upstream libraries that block patched dependency versions. It proposes Ranger, which restores compatible secure version ranges and alerts blocking libraries; the evaluation reports restoring 75.64% of ranges and automatically remediating 90.32% of vulnerable downstream projects.",
    "Approach for generating AADL model based on restricted natural language requirement template": "The paper defines a semi-structured restricted-natural-language template to reduce ambiguity in embedded-software requirements, then uses an abstract syntax graph to translate those requirements into AADL models while recording traceability links. An OSATE plugin and a spacecraft guidance, navigation, and control case study demonstrate the approach.",
}


def clean_text(value: str) -> str:
    value = re.sub(r"-\s*\n\s*", "", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def abstract_from(text: str) -> str:
    patterns = [
        r"\bAbstract\s*[—-]?\s*(.*?)(?=\b(?:Index Terms|Keywords)\b)",
        r"\bABSTRACT\s*(.*?)(?=\n\s*(?:1\s+INTRODUCTION|I\.\s+INTRODUCTION|INTRODUCTION))",
        r"\bAbstract\s*(.*?)(?=\n\s*(?:1\s+Introduction|I\.\s+INTRODUCTION|Introduction))",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.S)
        if match:
            abstract = clean_text(match.group(1))
            if len(abstract) > 120:
                return abstract
    return ""


def concise_summary(abstract: str) -> str:
    if not abstract:
        return ""
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", abstract)
    selected = []
    for sentence in sentences:
        if len(sentence) < 35:
            continue
        if not selected or re.search(r"\b(?:propose|present|develop|introduce|results?|show|demonstrate|find)\b", sentence, re.I):
            selected.append(sentence)
        if len(" ".join(selected)) >= 430 or len(selected) >= 3:
            break
    summary = " ".join(selected or sentences[:2])
    return summary[:620].rsplit(" ", 1)[0] + ("…" if len(summary) > 620 else "")


def figure_from(pdf_path: Path, slug: str) -> tuple[str, str, int] | None:
    doc = fitz.open(pdf_path)
    candidates = []
    priority_words = re.compile(r"framework|overview|workflow|architecture|pipeline|approach|system|process", re.I)
    caption_pattern = re.compile(r"^(?:Fig(?:ure)?\.?\s*\d+)[.:]?\s*(.+)", re.I)
    for page_number in range(min(10, len(doc))):
        page = doc[page_number]
        blocks = page.get_text("blocks")
        for block in blocks:
            text = clean_text(block[4])
            match = caption_pattern.match(text)
            if not match:
                continue
            score = 10 if priority_words.search(text) else 1
            figure_number = re.search(r"\d+", text)
            if figure_number and figure_number.group() == "1":
                score += 4
            candidates.append((score, page_number, fitz.Rect(block[:4]), text))
    if not candidates:
        return None
    _, page_number, caption_rect, caption = sorted(candidates, key=lambda item: (-item[0], item[1]))[0]
    page = doc[page_number]
    page_rect = page.rect
    height = min(page_rect.height * 0.46, max(220, caption_rect.y0 - page_rect.height * 0.08))
    clip = fitz.Rect(page_rect.x0 + 24, max(page_rect.y0 + 20, caption_rect.y0 - height), page_rect.x1 - 24, min(page_rect.y1 - 20, caption_rect.y1 + 14))
    pix = page.get_pixmap(matrix=fitz.Matrix(1.7, 1.7), clip=clip, alpha=False)
    filename = f"{slug}-representative.png"
    pix.save(FIGURES / filename)
    return filename, caption[:280], page_number + 1


def main() -> None:
    records = json.loads((CACHE / "records.json").read_text(encoding="utf-8"))
    insights = {}
    for index, record in enumerate(records, 1):
        title = record["title"].rstrip(",")
        item = {"status": "unavailable", "summary": "Paper full text is currently unavailable."}
        if record["status"] == "extracted":
            abstract = abstract_from(record.get("text", ""))
            summary = concise_summary(abstract) or MANUAL_SUMMARIES.get(title, "")
            item = {
                "status": "available" if summary else "unavailable",
                "summary": summary or "Paper full text could not be parsed reliably.",
            }
            pdf_path = CACHE / f"{record['slug']}.pdf"
            if summary and pdf_path.exists():
                try:
                    figure = figure_from(pdf_path, record["slug"])
                    if figure:
                        item.update({"figure": figure[0], "caption": figure[1], "page": figure[2]})
                except Exception as exc:
                    item["figure_error"] = type(exc).__name__
        insights[title] = item
        print(f"[{index:02d}/{len(records):02d}] {item['status']} figure={bool(item.get('figure'))}: {title}")
    OUTPUT.write_text(json.dumps(insights, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"available={sum(v['status'] == 'available' for v in insights.values())} figures={sum(bool(v.get('figure')) for v in insights.values())}")


if __name__ == "__main__":
    main()
