import pandas as pd
from aksharamukha import transliterate
import csv
import re
import os

# Get input file name from user
a = input("Enter the name of the file (without .csv extension): ")
input_file_path = a + '.csv'
final_output_csv = a + "_output_with_devanagari_aksharamukha.csv"

# Check if input file exists
if not os.path.exists(input_file_path):
    print(f"Error: File '{input_file_path}' not found!")
    exit()
def process_text(text):
    # Replace specific character combinations
    text = text.replace("aa~", "ā̃")
    text = text.replace("aa", "ā")
    text = text.replace("ee", "ē")
    text = text.replace("ii", "ī")
    text = text.replace("oo", "ō")
    text = text.replace("uu", "ū")
    text = text.replace("T", "ṭ")
    text = text.replace("a~", "ã")
    text = text.replace("e~", "ẽ")
    text = text.replace("i~", "ĩ")
    text = text.replace("o~", "õ")
    text = text.replace("u~", "ũ")
    text = text.replace("N", "ŋ")
    text = text.replace("ng", "ŋ")
    text = text.replace("&", "")
    text = text.replace("ã", "aṃ") 
    text = text.replace("ŋ", "ṅ")
    text = text.replace("u᷈", "uṃ")
    text = text.replace("õ", "oṃ")
    text = text.replace("ã", "aṃ")
    text = text.replace("ĩ", "iṃ")
    text = text.replace("ũ", "uṃ")
    text = text.replace("ẽ", "eṃ")
    text = text.replace("õ", "oṃ")
    text = text.replace("w", "v")
    text = text.replace("ā᷈", "āṃ")
    text = text.replace("ē", "eṃ") 
    
    
    # Handle hyphens and equals signs with adjacent spaces
    text = re.sub(r'\s*-\s*', '', text)  # Remove hyphens and adjacent spaces
    text = re.sub(r'\s*=\s*', '', text)  # Remove equals signs and adjacent spaces
        # Normalize spaces (replace multiple spaces with single space)
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def transliterate_to_devanagari(text):
    """Transliterate IPA/romanized text to Devanagari"""
    if pd.isna(text) or text.strip() == "":
        return ""
    
    try:
        # Using IAST as the source format for better accuracy with diacritical marks
        result = transliterate.process('IAST', 'Devanagari', str(text))
        result = result.replace("ं", "ँ")
        return result
    except Exception as e:
        print(f"Error transliterating '{text}': {str(e)}")
        return text  # Return original text if transliteration fails

# Load the CSV file
try:
    print(f"Reading file: {input_file_path}")
    
    # Try to read the CSV file, detecting delimiter
    with open(input_file_path, 'r', encoding='utf-8') as f:
        sample = f.read(1024)
        if '\t' in sample:
            delimiter = '\t'
        elif ',' in sample:
            delimiter = ','
        else:
            delimiter = ','  # default
    
    data = pd.read_csv(input_file_path, delimiter=delimiter, encoding='utf-8')
    print(f"Original shape: {data.shape}")
    print(f"Original columns: {list(data.columns)}")
    
except Exception as e:
    print(f"Error reading file: {e}")
    exit()

# Process each column that contains text
print("Processing text and creating transliterations...")

# Create a copy of the original data
processed_data = data.copy()

# Process each column
for col in data.columns:
    if data[col].dtype == 'object':  # Text columns
        print(f"Processing column: {col}")
        
        # Process the text (apply IPA formatting)
        processed_col_name = f"{col}_IPA_Processed"
        processed_data[processed_col_name] = data[col].apply(process_text)
        
        # Create Devanagari transliteration
        devanagari_col_name = f"{col}_Devanagari"
        processed_data[devanagari_col_name] = processed_data[processed_col_name].apply(transliterate_to_devanagari)

# Reorder columns to have original, processed, devanagari for each text column
final_columns = []
for col in data.columns:
    if data[col].dtype == 'object':  # Text columns
        final_columns.append(f"{col}_IPA_Processed")
        final_columns.append(f"{col}_Devanagari")
    else:
        final_columns.append(col)  # Keep non-text columns as is

# Create final dataframe with desired column order
final_data = processed_data[final_columns]

# Save the output to a new CSV file
try:
    final_data.to_csv(final_output_csv, index=False, encoding='utf-8')
    print(f"✅ Processing complete! Output saved to: {final_output_csv}")
    print(f"Total rows processed: {len(final_data)}")
    print(f"Final columns: {list(final_data.columns)}")
    
    # Display first few rows as preview
    print("\n📋 Preview of results:")
    print("=" * 100)
    
    # Show only first 3 rows and limit text length for readability
    preview_data = final_data.head(3).copy()
    for col in preview_data.columns:
        if preview_data[col].dtype == 'object':
            preview_data[col] = preview_data[col].astype(str).str[:80] + "..."
    
    print(preview_data.to_string(index=False))
    
except Exception as e:
    print(f"❌ Error saving final output: {e}")

print(f"\n🎉 Done! Check the file: {final_output_csv}")