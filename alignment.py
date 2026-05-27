from docx import Document
import string

INPUT_FILE = "Parasar Risi_presentation format -- cg review -- small capped_cg-review.docx"
OUTPUT_FILE = "aligned-parasar-risi.docx"


def is_roman_line(line):
    # Allow ASCII letters, IPA symbols, hyphens, equals, punctuation
    for ch in line:
        if ord(ch) > 127 and ch not in "āīūēōŋñṭḍṇṣṛḥṁʼ":
            return False
    return True


def align_interlinear(line1, line2, gap=2):
    words1 = line1.strip().split()
    words2 = line2.strip().split()

    if len(words1) != len(words2):
        return None

    out1 = ""
    out2 = ""
    cursor = 0

    for w1, w2 in zip(words1, words2):
        out1 = out1.ljust(cursor) + w1
        out2 = out2.ljust(cursor) + w2
        cursor += max(len(w1), len(w2)) + gap

    return out1.rstrip(), out2.rstrip()


doc = Document(INPUT_FILE)
new_doc = Document()

paras = doc.paragraphs
i = 0

while i < len(paras):
    line = paras[i].text.rstrip()

    # Preserve empty lines and sentence headers
    if not line or line.startswith("Sentence"):
        new_doc.add_paragraph(line)
        i += 1
        continue

    # Attempt gloss alignment
    if i + 1 < len(paras):
        next_line = paras[i + 1].text.rstrip()

        if is_roman_line(line) and is_roman_line(next_line):
            aligned = align_interlinear(line, next_line)
            if aligned:
                new_doc.add_paragraph(aligned[0])
                new_doc.add_paragraph(aligned[1])
                i += 2
                continue

    # Default: copy line exactly
    new_doc.add_paragraph(line)
    i += 1


new_doc.save(OUTPUT_FILE)
print("Done. Other parts of the document are unchanged.")
