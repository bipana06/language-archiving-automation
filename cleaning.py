import csv
import re
import logging

# Set up logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',
    handlers=[
        logging.FileHandler("replacement_log.txt"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger()

# Define the input and output file paths
input_file_path = '/Users/bipu/Desktop/Archiving_work/cleaning the room/cleaning-the-room.csv'
output_file_path = 'formatted_output.csv'

def process_text(text, row_num):
    original_text = text
    
    # Track specific replacements
    replacements_to_track = [
        ("aa~", "ā̃"),
        ("aa", "ā"),
        ("ee", "ē"),
        ("ii", "ī"),
        ("oo", "ō"),
        ("uu", "ū"),
        ("T", "ṭ"),
        ("a~", "ã"),
        ("e~", "ẽ"),
        ("i~", "ĩ"),
        ("o~", "õ"),
        ("u~", "ũ"),
        ("N", "ŋ"),
        ("ng", "ŋ")
    ]
    
    for old, new in replacements_to_track:
        # Find all occurrences
        positions = [m.start() for m in re.finditer(re.escape(old), text)]
        for pos in positions:
            logger.info(f"Row {row_num}: Replaced '{old}' with '{new}' at position {pos}")
            
        # Perform the replacement
        text = text.replace(old, new)
    
    # Other replacements (not logged)
    text = text.replace("|", "")
    text = text.replace("/", "")
    text = text.replace(".", "")
    text = text.replace(",", "")
    text = text.replace(";", "")
    text = text.replace("'", "")
    text = text.replace("-", "")
    text = text.replace("?", "")
    text = text.replace("—", "")
    text = text.replace("–", "")
    text = text.replace("!", "")
    text = text.replace("&", "")
    
    # Handle hyphens and equals signs with adjacent spaces
    text = re.sub(r'\s*-\s*', '', text)  # Remove hyphens and adjacent spaces
    text = re.sub(r'\s*=\s*', '', text)  # Remove equals signs and adjacent spaces
    
    return text

# Read and process each row individually
with open(input_file_path, 'r', newline='', encoding='utf-8') as input_file, \
     open(output_file_path, 'w', newline='', encoding='utf-8') as output_file:
    
    csv_reader = csv.reader(input_file)
    writer = csv.writer(output_file, delimiter='\t')
    
    # Write the header
    writer.writerow(["A_phrase-txt-new-fonipa-x-dol"])
    
    # Process each row individually
    for row_num, row in enumerate(csv_reader, 1):
        if row:  # Check if row is not empty
            # Process the text in this row
            processed_text = process_text(row[0], row_num)
            # Normalize spaces (replace multiple spaces with single space)
            processed_text = re.sub(r'\s+', ' ', processed_text).strip()
            if processed_text:  # Only write non-empty processed text
                writer.writerow([processed_text])

print("Data has been processed and formatted into table structure.")
print("Replacement logs have been saved to replacement_log.txt")