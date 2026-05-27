"""
interlinear_to_csv.py
─────────────────────
Convert an interlinear-glossed .docx file (3Kids format) to a CSV with:
  Column 1 – Transcription       (romanisation, cleaned)
  Column 2 – English Translation
  Column 3 – Nepali Translation

Usage:
    python interlinear_to_csv.py input.docx output.csv

Requirements:
    Python 3.8+  —  no external tools needed (reads .docx directly via zipfile)
"""

import re
import csv
import sys
import os
import zipfile
import xml.etree.ElementTree as ET


# ── Step 1: extract plain text paragraphs from .docx ─────────────────────────

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

def extract_paragraphs(docx_path: str) -> list:
    """
    Read word/document.xml from the .docx zip and return a list of paragraph
    strings, preserving all Unicode characters (macrons, Devanagari, etc.).
    """
    with zipfile.ZipFile(docx_path) as z:
        with z.open("word/document.xml") as f:
            tree = ET.parse(f)

    body = tree.getroot().find(f".//{{{W}}}body")
    paragraphs = []
    for para in body.iter(f"{{{W}}}p"):
        parts = []
        for run in para.iter(f"{{{W}}}r"):
            for t in run.findall(f"{{{W}}}t"):
                parts.append(t.text or "")
        line = "".join(parts).strip()
        paragraphs.append(line)
    return paragraphs


# ── Step 2: helpers ───────────────────────────────────────────────────────────

DEVANAGARI = re.compile(r"[\u0900-\u097F]")

def has_dev(s: str) -> bool:
    return bool(DEVANAGARI.search(s))

_JUNK = re.compile(r"^[.,;|!?\\]+$")

def clean_romanisation(line: str) -> str:
    """
    Clean one romanisation line for the Transcription column:
      - Remove morpheme-boundary markers (= and -) by concatenating parts:
            thi-gur  →  thigur
            rājā=e   →  rājāe
            des=ku   →  desku
      - Drop standalone punctuation tokens ( . , ; | ! ? )
      - Lowercase the first character
    Preserves: macrons (ā ē ū), nasalised vowels (ĩ ẽ ã), IPA diacritics
    """
    out = []
    for tok in line.split():
        tok = tok.strip(".,;|!?\\")
        if not tok or _JUNK.match(tok):
            continue
        tok = re.sub(r"[=\-]", "", tok)
        if tok:
            out.append(tok)
    result = " ".join(out)
    if result:
        result = result[0].lower() + result[1:]
    return result

def is_sentence_header(line: str) -> bool:
    return bool(re.match(r"^Sentence\s+\d+", line, re.IGNORECASE))

def is_english(line: str) -> bool:
    """English prose: starts with capital, no Devanagari, at least 2 words."""
    if not line or has_dev(line):
        return False
    return bool(re.match(r'^[A-Z"\(]', line)) and len(line.split()) >= 2


# ── Step 3: split into sentence blocks and parse ──────────────────────────────

def parse(paragraphs: list) -> list:
    # Group paragraphs into per-sentence blocks
    blocks = []
    current = []
    for p in paragraphs:
        if is_sentence_header(p):
            if current:
                blocks.append(current)
            current = [p]
        else:
            if current:  # skip anything before the first "Sentence N"
                current.append(p)
    if current:
        blocks.append(current)

    rows = []

    for lines in blocks:
        # Drop empty paragraphs within the block
        lines = [l for l in lines if l]
        if not lines:
            continue

        romanisation_segments = []
        english_parts = []

        i = 1  # index 0 is the "Sentence N" header
        while i < len(lines):
            line = lines[i]

            # ── Devanagari source line ────────────────────────────────────────
            # Each interlinear segment has this structure:
            #   [i+0]  Devanagari source script
            #   [i+1]  romanisation   ← we want this
            #   [i+2]  gloss line(s)
            if has_dev(line) and not is_english(line):
                if i + 1 < len(lines):
                    nxt = lines[i + 1]
                    if not has_dev(nxt) and not is_english(nxt) and not is_sentence_header(nxt):
                        romanisation_segments.append(nxt)
                        i += 2
                        continue
                i += 1
                continue

            # ── English translation ───────────────────────────────────────────
            if is_english(line):
                english_parts.append(line)
                i += 1
                continue

            i += 1

        # ── Transcription: join sub-segments with two spaces ──────────────────
        parts = [clean_romanisation(r) for r in romanisation_segments]
        transcription = " ".join(p for p in parts if p)

        # ── English: take the longest captured English paragraph ──────────────
        english = max(english_parts, key=len) if english_parts else ""

        # ── Nepali: Devanagari paragraph(s) that come AFTER the English line ───
        last_en_idx = max(
            (idx for idx, l in enumerate(lines) if is_english(l)),
            default=-1
        )
        nepali = ""
        if last_en_idx >= 0:
            nep_parts = [
                l for l in lines[last_en_idx + 1:]
                if has_dev(l) and not is_sentence_header(l)
            ]
            nepali = " ".join(nep_parts)

        if not nepali:
            # Fallback: longest Devanagari line in the whole block
            dev = [l for l in lines[1:] if has_dev(l) and len(l) > 10]
            nepali = max(dev, key=len) if dev else ""

        rows.append({
            "Transcription": transcription,
            "English Translation": english,
            "Nepali Translation": nepali,
        })

    return rows


# ── Step 4: write CSV ─────────────────────────────────────────────────────────

def write_csv(rows: list, csv_path: str) -> None:
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["Transcription", "English Translation", "Nepali Translation"]
        )
        writer.writeheader()
        writer.writerows(rows)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python interlinear_to_csv.py input.docx output.csv")

    docx_path, csv_path = sys.argv[1], sys.argv[2]

    if not os.path.isfile(docx_path):
        sys.exit(f"[ERROR] File not found: {docx_path}")

    print(f"Reading {docx_path} …")
    paragraphs = extract_paragraphs(docx_path)
    print(f"  {len(paragraphs)} paragraphs found")

    print("Parsing sentences …")
    rows = parse(paragraphs)

    print(f"Writing {len(rows)} rows to {csv_path} …")
    write_csv(rows, csv_path)

    print(f"\n✓ Done — {len(rows)} sentences exported to {csv_path}")

    # Quick preview
    print("\n--- Preview (first 3 rows) ---")
    for i, row in enumerate(rows[:3], 1):
        print(f"\nSentence {i}:")
        print(f"  Transcription      : {row['Transcription']}")
        print(f"  English Translation: {row['English Translation']}")
        print(f"  Nepali Translation : {row['Nepali Translation']}")