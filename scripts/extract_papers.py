from __future__ import annotations

import json
import re
import ssl
import sys
import urllib.request
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".paper-cache"
OUT = ROOT / "img_cs" / "paper_figures"

EXTRA_LINKS = {
    "ATLAS: Agentic Taxonomy of Large-Scale Software Ecosystems": "https://arxiv.org/pdf/2606.21597",
    "Break to Adapt: Knowledge-Based Updates of Breaking Dependencies in JavaScript": "https://nesa.zju.edu.cn/download/auto_20260423_yifan-2026fse.pdf",
    "Causality-aware Safety Testing for Autonomous Driving Systems": "https://arxiv.org/pdf/2506.08688",
    "Scratching the Iceberg: Unveiling the Outdated Third-Party Native Libraries in Android Apps": "https://sen-chen.github.io/pdf/C60-SANER2026-Scratching%20the%20Iceberg%20Unveiling%20the%20Outdated%20Third-Party%20Native%20Libraries%20in%20Android%20Apps.pdf",
    "FedMut: Generalized Federated Learning via Stochastic Mutation": "https://ojs.aaai.org/index.php/AAAI/article/download/29146/30169",
}


def slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:72]


def publications() -> list[dict[str, str]]:
    html = (ROOT / "pubs.html").read_text(encoding="utf-8")
    entries = []
    for line in html.splitlines():
        if '<a class="media"' not in line:
            continue
        href = re.search(r'<a class="media" href="([^"]*)"', line)
        citation = line.split("</strong>", 1)[1] if "</strong>" in line else line
        quoted = re.findall(r'"([^"]+)"', citation)
        title_text = max(quoted, key=len) if quoted else ""
        venue = re.search(r'<strong>([^<]+)</strong>', line)
        if title_text:
            entries.append({
                "title": title_text,
                "href": EXTRA_LINKS.get(title_text, href.group(1) if href else ""),
                "venue": venue.group(1) if venue else "",
            })
    return entries


def pdf_url(href: str) -> str | None:
    if not href:
        return None
    if href.startswith("img_cs/pdf/"):
        return href
    if "arxiv.org/abs/" in href:
        return href.replace("/abs/", "/pdf/")
    if "arxiv.org/pdf/" in href or href.lower().endswith(".pdf") or "article/download/" in href:
        return href
    return None


def fetch(url: str, destination: Path) -> tuple[bool, str]:
    if url.startswith("img_cs/pdf/"):
        source = ROOT / url
        if source.exists():
            destination.write_bytes(source.read_bytes())
            return True, "local"
        return False, "local file missing"
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Codex paper metadata audit"})
    try:
        with urllib.request.urlopen(request, timeout=45, context=ssl.create_default_context()) as response:
            data = response.read()
            content_type = response.headers.get("Content-Type", "")
        if not data.startswith(b"%PDF"):
            return False, f"not PDF ({content_type})"
        destination.write_bytes(data)
        return True, f"downloaded {len(data)} bytes"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def extract(pdf_path: Path, slug: str) -> dict:
    reader = PdfReader(str(pdf_path))
    text_pages = []
    images = []
    for page_index, page in enumerate(reader.pages[:10]):
        try:
            text_pages.append(page.extract_text() or "")
        except Exception:
            text_pages.append("")
        try:
            for image_index, image in enumerate(page.images):
                if len(image.data) < 20_000:
                    continue
                ext = Path(image.name).suffix.lower() or ".png"
                name = f"{slug}-p{page_index + 1}-{image_index + 1}{ext}"
                target = OUT / name
                target.write_bytes(image.data)
                images.append({"file": name, "page": page_index + 1, "bytes": len(image.data)})
        except Exception:
            pass
    return {"pages": len(reader.pages), "text": "\n\n".join(text_pages), "images": images}


def main() -> int:
    CACHE.mkdir(exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for index, paper in enumerate(publications(), 1):
        slug = slugify(paper["title"])
        url = pdf_url(paper["href"])
        record = {**paper, "slug": slug, "pdf_url": url, "status": "unavailable"}
        if url:
            pdf_path = CACHE / f"{slug}.pdf"
            if pdf_path.exists() and pdf_path.read_bytes()[:4] == b"%PDF":
                ok, detail = True, "cached"
            else:
                ok, detail = fetch(url, pdf_path)
            record["fetch"] = detail
            if ok:
                try:
                    record.update(extract(pdf_path, slug))
                    record["status"] = "extracted"
                except Exception as exc:
                    record["status"] = "extract-failed"
                    record["error"] = f"{type(exc).__name__}: {exc}"
        records.append(record)
        print(f"[{index:02d}/{len(publications()):02d}] {record['status']}: {paper['title']}", flush=True)
    (CACHE / "records.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"records={len(records)} extracted={sum(r['status'] == 'extracted' for r in records)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
