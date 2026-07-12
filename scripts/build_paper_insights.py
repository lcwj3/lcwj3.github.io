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
    "ATLAS: Agentic Taxonomy of Large-Scale Software Ecosystems": "ATLAS combines LLM knowledge with real repository distributions to construct and iteratively refine a hierarchical taxonomy of open-source projects. Evaluated on 54,387 GitHub repositories, it achieves an 83.13% taxonomy-quality F-score on the benchmark, exceeds the best baseline by 15 percentage points, and improves software-alternative discovery to 85.71% precision at rank one.",
    "Break to Adapt: Knowledge-Based Updates of Breaking Dependencies in JavaScript": "The paper studies how JavaScript libraries document breaking changes and finds that 83.8% maintain records, though these records are often fragmented or vague. It introduces BDUpdater, an agent-based framework that mines and structures this knowledge to locate affected client code and guide LLM-based migrations; evaluation on 13 libraries and 84 clients reports semantically equivalent repairs for 90.5% of breaking updates at about $0.05 per client.",
    "Bridging Expert Reasoning and LLM Detection: A Knowledge-Driven Framework for Malicious Packages": "IntelGuard builds a structured knowledge base from more than 8,000 threat-intelligence reports, then combines retrieval with LLM reasoning to judge whether package behavior matches its intended function. On 4,027 real-world packages it reaches 99% accuracy and a 0.50% false-positive rate, retains 96.5% accuracy on obfuscated code, and discovers 54 previously unreported malicious PyPI packages.",
    "Scratching the Iceberg: Unveiling the Outdated Third-Party Native Libraries in Android Apps": "The study constructs AndroidNL, a dataset containing more than 60,000 Android native libraries and 292,000 versions, to support identification and lifecycle analysis of binary C/C++ dependencies. AndroidNL traces 85.1% of binaries in real apps and improves the accuracy of the LibRARIAN composition-analysis tool by at least 78.4%, while the follow-up analysis exposes widespread technical lag in native-library updates.",
    "IntelliRadar: A Comprehensive Platform to Pinpoint Malicious Package Information from Cyber Intelligence": "IntelliRadar searches unstructured sources such as social media and developer forums, then uses domain-specific LLM prompting to extract and validate malicious-package intelligence. It builds a database of 34,313 NPM and PyPI package names with 97.91% extraction precision, finds thousands more entries than OSV and Snyk, and often captures reports earlier than Snyk.",
    "Open Source, Hidden Costs: A Systematic Literature Review on OSS License Management": "This systematic review analyzes 80 studies on open-source license management and organizes the field into license identification, risk assessment, and risk mitigation. It synthesizes the limitations of current techniques, discusses new challenges introduced by rapidly evolving licenses and code-generating LLMs, and derives research directions and practical recommendations for license governance.",
    "Evolaris: A Roadmap to Self-Evolving Software Intelligence Management": "Evolaris proposes a multi-agent architecture for continuously collecting, parsing, mapping, validating, and reasoning over software-threat intelligence from fragmented formal and informal sources. Agents share context while handling discovery, gap completion, validation, and risk detection, allowing the knowledge system to adapt as new threats and evidence emerge.",
    "Doctor: Optimizing Container Rebuild Efficiency by Instruction Re-Orchestration": "Doctor reorders Dockerfile instructions using dependency analysis, historical modification frequency, and weighted topological sorting so frequently changed steps invalidate less cached work. Across 2,000 GitHub repositories, it improves 92.75% of Dockerfiles and reduces rebuild time by 26.5% on average while preserving functional similarity in 86.2% of cases.",
    "Fixing Outside the Box: Uncovering Tactics for Open-Source Security Issue Management": "The paper analyzes 21,187 GitHub security issues and develops a hierarchical taxonomy of 44 remediation tactics used by open-source communities. It finds that 44% of community tactics are unsupported by state-of-the-art tools and that 54% of CVEs lack remediation suggestions, showing how community discussions can broaden actionable guidance beyond upgrades and source patches.",
    "Drop the Golden Apples: Identifying Third-Party Reuse by DB-Less Software Composition Analysis": "This work proposes DB-Less SCA, which replaces a heavy prebuilt component database with LLM-guided evidence retrieval from the open web, mirroring how analysts confirm third-party reuse. Experiments on Android native-library identification and copy-based C/C++ reuse show that database-less evidence can support software composition analysis for artifacts poorly covered by conventional indexes.",
    "Catch the Butterfly: Peeking into the Terms and Conflicts among SPDX Licenses": "The study builds a curated dataset of 453 SPDX licenses with standardized terms and conflict labels, including copyleft conflicts, and identifies three major classes of license conflict. Two empirical studies then compare license similarities and incompatibilities and revisit how licenses are used and conflict in the NPM ecosystem.",
    "Empirical Analysis of Vulnerabilities Life Cycle in Golang Ecosystem": "This work reconstructs the Golang vulnerability lifecycle by integrating data from multiple sources and measuring delays from vulnerability introduction through patch propagation. It finds that 66.10% of modules are affected and identifies two major forms of lag, concluding that faster patch releases and indexing would substantially improve ecosystem security.",
    "ModuleGuard: Understanding and Detecting Module Conflicts in Python Ecosystem": "The paper characterizes 97 real Python module-conflict issues, derives three conflict patterns, and introduces InstSimulator and ModuleGuard for semantic, installation-aware conflict detection. A study of 4.2 million PyPI packages and 3,711 popular GitHub projects shows that conflicts remain widespread, particularly through modules hidden in direct and transitive dependencies.",
    "FedMut: Generalized Federated Learning via Stochastic Mutation": "FedMut perturbs the global model according to gradient changes and distributes the resulting intermediate models to clients, encouraging federated optimization to converge in flatter and better-generalizing regions. Experiments across heterogeneous-data settings show consistent improvements over FedAvg-based training without requiring clients to share raw data.",
    "Demystifying Compiler Unstable Feature Usage and Impacts in the Rust Ecosystem": "The paper develops precise extraction and dependency-resolution techniques to study Rust unstable features across the package ecosystem. Its empirical analysis traces how those features are used and propagated through dependencies, providing evidence and tooling to help compiler and package maintainers reduce ecosystem instability.",
    "Software Architecture Recovery with Information Fusion": "SARIF recovers software architecture by adaptively fusing three fine-grained sources: code dependencies, textual semantics, and folder structure. Across six projects with published ground truth and three industrially labeled projects, it outperforms nine state-of-the-art recovery techniques by 36.1% on average.",
    "Mitigating Persistence of Open-Source Vulnerabilities in Maven Ecosystem": "This work traces ecosystem-wide vulnerability persistence to upstream libraries that block patched dependency versions. It proposes Ranger, which restores compatible secure version ranges and alerts blocking libraries; the evaluation reports restoring 75.64% of ranges and automatically remediating 90.32% of vulnerable downstream projects.",
    "Who is the Real Hero? Measuring Developer Contribution via Multi-dimensional Data Integration": "CVALUE scores developer contributions by fusing the amount, understandability, and inter- and intra-function impact of code changes instead of relying on changed-line counts. It improves agreement with manually labeled ground truth by 19.59% on 10 projects and, in a study of 174 projects, identifies 2,282 developers with inflated commits.",
    "An Empirical Study of Malicious Code In PyPI Ecosystem": "The study builds a multi-source dataset of 4,669 malicious PyPI package files and classifies their behavior into five categories. More than half combine multiple malicious behaviors, 74.81% can enter downstream projects through source installation, and over 72% of reported packages remain for extended periods on mirror servers, motivating lifecycle-wide mitigations.",
    "A Comprehensive Study on Quality Assurance Tools for Java": "This study selects six free or open-source Java quality-assurance tools from 148 candidates and evaluates their rule coverage, bug-detection effectiveness, warning usefulness, and runtime. The assessment maps rules to CWE, tests 1,425 bugs across five benchmarks, and measures performance on 1,049 projects to provide evidence-based guidance for tool developers and users.",
    "Towards Understanding Third-party Library Dependency in C/C++ Ecosystem": "The paper consolidates C/C++ library databases, package managers, and dependency patterns into a large-scale dependency detector suited to an ecosystem without a unified package manager. Applying it to 24,000 GitHub repositories reveals the characteristics of C/C++ third-party dependencies and yields implications for package management and software composition analysis.",
    "Hierarchical Behavior Annex: Towards an AADL Functional Specification Extension": "The paper extends AADL's Behavioral Annex with HBA, which directly represents concurrent, composite, and hierarchical automata without decomposing them into large numbers of threads. It formally defines HBA syntax and semantics, provides a metamodel plus graphical and textual OSATE editors, and validates the extension through an industrial case study.",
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
    substantive = [sentence.strip() for sentence in sentences if len(sentence.strip()) >= 35]
    if not substantive:
        return ""
    selected = [substantive[0]]
    method = next((sentence for sentence in substantive if re.search(r"\b(?:we propose|we present|we develop|we introduce|this paper proposes)\b", sentence, re.I)), None)
    result = next((sentence for sentence in reversed(substantive) if re.search(r"\b(?:experiments?|evaluation|results?|show|demonstrate|outperform|improv|achiev|findings?)\b", sentence, re.I)), None)
    for sentence in (method, result):
        if sentence and sentence not in selected:
            selected.append(sentence)
    return " ".join(selected[:3])


def figure_from(pdf_path: Path, slug: str) -> tuple[str, str, int] | None:
    doc = fitz.open(pdf_path)
    candidates = []
    priority_words = re.compile(r"framework|overview|workflow|architecture|pipeline|approach|system|process", re.I)
    caption_pattern = re.compile(r"^(?:Fig(?:ure)?\.?\s*\d+)\s*[.:]\s*(.+)", re.I)
    loose_caption_pattern = re.compile(r"^(?:Fig(?:ure)?\.?\s*\d+)\s+(.+)", re.I)
    for page_number in range(min(10, len(doc))):
        page = doc[page_number]
        blocks = page.get_text("blocks")
        for block in blocks:
            text = clean_text(block[4])
            match = caption_pattern.match(text)
            if not match and len(text) <= 160 and not re.search(r"\b(?:presents?|shows?|illustrates?|demonstrates?|provides?)\b", text, re.I):
                match = loose_caption_pattern.match(text)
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
    height = min(page_rect.height * 0.34, max(185, caption_rect.y0 - page_rect.height * 0.08))
    x0, x1 = page_rect.x0 + 18, page_rect.x1 - 18
    clip = fitz.Rect(x0, max(page_rect.y0 + 20, caption_rect.y0 - height), x1, min(page_rect.y1 - 20, caption_rect.y1 + 14))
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
            summary = MANUAL_SUMMARIES.get(title, "") or concise_summary(abstract)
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
