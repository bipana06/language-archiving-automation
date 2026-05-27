from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
import os
import re
import sys

def copy_run_formatting(source_run, target_run):
    """Copy formatting from source run to target run"""
    if source_run.bold is not None:
        target_run.bold = source_run.bold
    if source_run.italic is not None:
        target_run.italic = source_run.italic
    if source_run.underline is not None:
        target_run.underline = source_run.underline
    if source_run.font.name:
        target_run.font.name = source_run.font.name
    if source_run.font.size:
        target_run.font.size = source_run.font.size

def split_run_with_smallcaps(para, run, run_index):
    """
    Split a run into segments, applying small caps only to abbreviations.
    Returns list of converted abbreviations.
    """
    text = run.text
    
    if not text.strip():
        return []
    
    # Pattern to find grammatical abbreviations
    pattern = r'\b([A-Z][A-Z0-9]*[a-z]?[A-Z]*|[0-9]+[a-z]*[A-Z]+[A-Z0-9]*)\b'
    
    segments = []
    last_end = 0
    converted = []
    
    for match in re.finditer(pattern, text):
        start, end = match.span()
        abbrev = match.group(1)
        
        # Add text before abbreviation (if any)
        if start > last_end:
            segments.append((text[last_end:start], False))
        
        # Add the abbreviation
        segments.append((abbrev, True))
        converted.append(abbrev)
        last_end = end
    
    # Add remaining text (if any)
    if last_end < len(text):
        segments.append((text[last_end:], False))
    
    # If no abbreviations found, return empty
    if not converted:
        return []
    
    # If only one segment and it's all abbreviation, just modify in place
    if len(segments) == 1 and segments[0][1]:
        run.text = segments[0][0].lower()
        run.font.small_caps = True
        return converted
    
    # Get the position of this run in the paragraph
    p_element = para._element
    run_element = run._element
    run_position = list(p_element).index(run_element)
    
    # Insert new runs for each segment at the correct position
    for i, (seg_text, is_abbrev) in enumerate(segments):
        new_run = para.add_run(seg_text)
        copy_run_formatting(run, new_run)
        
        if is_abbrev:
            new_run.text = seg_text.lower()
            new_run.font.small_caps = True
        
        # Move the new run to the correct position
        new_run_element = new_run._element
        p_element.remove(new_run_element)
        p_element.insert(run_position + i + 1, new_run_element)
    
    # Remove the original run
    p_element.remove(run_element)
    
    return converted

def process_document(input_filename):
    """Process a Word document and convert abbreviations to small caps"""
    
    print(f"\nProcessing: {input_filename}")
    print("="*60)
    
    try:
        doc = Document(input_filename)
        
        total_conversions = 0
        paragraphs_with_conversions = 0
        
        # Process every paragraph
        for para_num, para in enumerate(doc.paragraphs, 1):
            if not para.text.strip():
                continue
            
            conversions_in_para = 0
            converted_items = []
            
            # Process runs in reverse order to avoid index issues
            runs_to_process = list(enumerate(para.runs))
            
            for run_idx, run in runs_to_process:
                try:
                    converted = split_run_with_smallcaps(para, run, run_idx)
                    
                    if converted:
                        conversions_in_para += len(converted)
                        converted_items.extend(converted)
                except Exception as e:
                    # If there's an error with a specific run, skip it
                    print(f"  Warning: Could not process run in para {para_num}: {e}")
                    continue
            
            # Log conversions
            if conversions_in_para > 0:
                paragraphs_with_conversions += 1
                total_conversions += conversions_in_para
                
                para_preview = para.text[:80] + ("..." if len(para.text) > 80 else "")
                print(f"\nPara {para_num}: {para_preview}")
                print(f"  ✓ Converted ({conversions_in_para}): {', '.join(converted_items[:10])}")
                if len(converted_items) > 10:
                    print(f"    ... and {len(converted_items) - 10} more")
        
        # Generate output filename
        base, ext = os.path.splitext(input_filename)
        output_filename = f"{base}_formatted{ext}"
        
        # Save document
        doc.save(output_filename)
        
        # Summary
        print("\n" + "="*60)
        print("COMPLETE!")
        print("="*60)
        print(f"Paragraphs processed: {len(doc.paragraphs)}")
        print(f"Paragraphs with conversions: {paragraphs_with_conversions}")
        print(f"Total conversions: {total_conversions}")
        print(f"Saved as: {output_filename}")
        
        return output_filename
        
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def main():
    # Check if filename provided as argument
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    else:
        # Ask for filename
        input_file = input("Enter the Word document filename: ").strip()
    
    # Check if file exists
    if not os.path.exists(input_file):
        print(f"ERROR: File '{input_file}' not found!")
        return
    
    # Process the document
    process_document(input_file)

if __name__ == "__main__":
    main()