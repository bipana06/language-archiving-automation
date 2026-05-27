"""
add_nepali_translation.py
─────────────────────────
Reads the CSV produced by interlinear_to_csv.py and adds a 4th column
"New Nepali Translation" using the Groq API.

The prompt gives the model:
  • The English translation  (source of truth)
  • The existing Nepali translation  (context / reference)
and asks for a clean, corrected Nepali translation.

Usage:
    python add_nepali_translation.py input.csv output.csv

Requirements:
    pip install groq
    export GROQ_API_KEY="gsk_..."   (or paste your key in API_KEY below)
"""

import csv
import os
import sys
import time
from groq import Groq

# ── Config ────────────────────────────────────────────────────────────────────

API_KEY   = ""   #  paste your key here as a string
MODEL     = "llama-3.3-70b-versatile"             # strong multilingual model on Groq
DELAY_SEC = 0.5                                   # pause between calls (rate limit safety)

SYSTEM_PROMPT = """\
You are a professional Nepali translator working on a linguistic corpus of a folktale.
Your job is to produce a clean, natural, idiomatic Nepali translation of each English sentence.

You will be given:
1. The English sentence (source of truth).
2. An existing Nepali translation (for context — it may have errors or be outdated).

Rules:
- Base the new translation primarily on the English.
- Use the existing Nepali as a reference for style, proper nouns, and story context.
- Output ONLY the Nepali translation — no explanation, no romanisation, no extra text.
- Use standard, natural Nepali (Devanagari script).
"""

def translate_row(client: Groq, english: str, nepali_existing: str) -> str:
    user_msg = (
        f"English: {english}\n"
        f"Existing Nepali (reference): {nepali_existing}\n\n"
        f"Provide the corrected Nepali translation:"
    )
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=512,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": user_msg},
        ],
    )
    return response.choices[0].message.content.strip()


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python add_nepali_translation.py input.csv output.csv")

    in_path, out_path = sys.argv[1], sys.argv[2]

    if not os.path.isfile(in_path):
        sys.exit(f"[ERROR] File not found: {in_path}")

    if not API_KEY:
        sys.exit(
            "[ERROR] No API key found.\n"
            "Set it with:  export GROQ_API_KEY='gsk_...'\n"
            "Or paste it directly into the API_KEY variable in this script."
        )

    client = Groq(api_key=API_KEY)

    # Read input CSV
    with open(in_path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    print(f"Loaded {len(rows)} rows from {in_path}")
    print(f"Translating with {MODEL} …\n")

    out_rows = []
    for i, row in enumerate(rows, 1):
        english = row.get("English Translation", "").strip()
        nepali  = row.get("Nepali Translation", "").strip()

        if not english:
            new_nepali = ""
            print(f"  [{i:3d}/{len(rows)}] (skipped — no English)")
        else:
            try:
                new_nepali = translate_row(client, english, nepali)
                print(f"  [{i:3d}/{len(rows)}] {english[:60]}")
                print(f"           → {new_nepali[:70]}")
            except Exception as e:
                print(f"  [{i:3d}/{len(rows)}] ERROR: {e}")
                new_nepali = ""

        out_row = dict(row)
        out_row["New Nepali Translation"] = new_nepali
        out_rows.append(out_row)

        if i < len(rows):
            time.sleep(DELAY_SEC)

    # Write output CSV
    fieldnames = list(rows[0].keys()) + ["New Nepali Translation"]
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(out_rows)

    print(f"\n✓ Done — saved to {out_path}")