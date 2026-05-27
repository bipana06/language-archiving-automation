By Bipana Bastola
# Linguistic Data Processing Pipeline

This folder contains Python scripts to process linguistic transcription data from raw CSV format through romanization cleaning, Devanagari script conversion, and Nepali translation generation.

## Complete Workflow

### Step 1: Clean Romanization (Optional)
**Script:** `cleaning.py`

**Purpose:** Normalize romanization conventions and log all replacements.

**Input:** Raw CSV file path (hardcoded in script)
- Expected columns: transcription data

**Output:** 
- `formatted_output.csv` – cleaned transcription data
- `replacement_log.txt` – detailed log of all character replacements

**Character Replacements Applied:**
- `aa~` → `ā̃` | `aa` → `ā` | `ee` → `ē` | `ii` → `ī` | `oo` → `ō` | `uu` → `ū`
- `a~` → `ã` | `e~` → `ẽ` | `i~` → `ĩ` | `o~` → `õ` | `u~` → `ũ`
- `T` → `ṭ` | `N` → `ŋ` | `ng` → `ŋ` | `w` → `v`
- Removes `&`, `-`, `=` characters

**How to Run:**
```bash
python3 cleaning.py
```

---

### Step 2: Convert to Devanagari Script
**Script:** `getting_dolakha_devanagari.py`

**Purpose:** Transliterate cleaned romanization to Devanagari script using the Aksharamukha library.

**Input:** CSV file (you are prompted for filename)
```bash
python3 getting_dolakha_devanagari.py
# When prompted, enter filename WITHOUT .csv extension
# Example: if your file is "formatted_output.csv", enter: formatted_output
```

**Output:** `{filename}_output_with_devanagari_aksharamukha.csv`
- New column with Devanagari transliteration of the transcription

**Requirements:**
```bash
pip3 install aksharamukha pandas
```

---

### Step 3: Create Interlinear CSV from Word Document
**Script:** `presentationformat_to_transcription_translation_organizer.py`

**Purpose:** Extract interlinear-glossed data from a formatted .docx file and convert to structured CSV.

**Input:** Word document (.docx) with interlinear glosses
- Expected structure: Sentence headers followed by alternating romanization, English, and Nepali lines

**Output:** CSV with three columns:
1. **Transcription** – romanized text (cleaned)
2. **English Translation** – English gloss
3. **Nepali Translation** – existing Nepali translation

**How to Run:**
```bash
python3 presentationformat_to_transcription_translation_organizer.py input_file.docx output_file.csv
```

---

### Step 4: Improve Nepali Translations Using AI
**Script:** `add_nepali_translation.py`

**Purpose:** Use the Groq API (LLaMA 3.3 70B model) to generate corrected, professional Nepali translations based on English text and existing translations as context.

**Input:** CSV file from Step 3 (3 columns: Transcription, English, Nepali)
```bash
python3 add_nepali_translation.py input.csv output.csv
```

**Output:** CSV with 4 columns (original 3 + new column):
4. **New Nepali Translation** – AI-generated, corrected Nepali translation

**Requirements:**
```bash
pip3 install groq
```

**Configuration:**
- Edit the `API_KEY` variable in the script (or set `GROQ_API_KEY` environment variable)
- Default model: `llama-3.3-70b-versatile`
- Rate limit delay: 0.5 seconds between requests


## Complete Example Flow

```bash
# 1. Clean and normalize your raw transcription CSV
python3 cleaning.py
# → produces: formatted_output.csv

# 2. Add Devanagari script version
python3 getting_dolakha_devanagari.py
# Enter: formatted_output
# → produces: formatted_output_output_with_devanagari_aksharamukha.csv

# 3. OR: Extract glosses from Word document
python3 presentationformat_to_transcription_translation_organizer.py story.docx story.csv
# → produces: story.csv (with Transcription, English, Nepali columns)

# 4. For Nepali translations with AI -- validate manually
python3 add_nepali_translation.py story.csv story_final.csv
# → produces: story_final.csv (with New Nepali Translation column)
```

---

## Folder Structure

```
Scripts/
├── cleaning.py                                      # Step 1: Romanization cleaning
├── getting_dolakha_devanagari.py                   # Step 2: Devanagari conversion
├── presentationformat_to_transcription_translation_organizer.py  # Step 3: Word to CSV
├── add_nepali_translation.py                       # Step 4: AI Nepali translation
├── alignment.py                                     # Step 5: Word document alignment
├── README.md     
├── pratt.py                                     # generate an eaf file with pratt file
└── small Caps formatting/                          # Reference: small caps formatting guide
```

---

## Output Files

Common output files you'll generate:

| Filename | Description |
|----------|-------------|
| `formatted_output.csv` | Cleaned romanization |
| `{filename}_output_with_devanagari_aksharamukha.csv` | Romanization + Devanagari |
| `{filename}.csv` | Extracted interlinear data (Transcription, English, Nepali) |
| `{filename}_final.csv` | CSV with AI-improved Nepali translations |
| `replacement_log.txt` | Detailed log of character replacements |

---

## Notes

- All scripts use **UTF-8 encoding** for proper Devanagari and special character support
- The Groq API requires an active API key for Step 4
- Input files should use **UTF-8 encoding** for reliable processing
- For Small Caps formatting in Word documents, see the `small Caps formatting/` folder

---

## Dependencies

### Required
```bash
pip3 install aksharamukha pandas python-docx groq
```
