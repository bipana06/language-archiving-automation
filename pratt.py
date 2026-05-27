import textgrid
import pympi
import os

# 1. Load your TextGrid data
tg = textgrid.TextGrid.fromFile('/Users/bipu/Desktop/Archiving_work/cleaning the room/Cleaning-the-Room.TextGrid')
tg_tier = tg.getFirst('Text')

# 2. Load your Template (.etf) as an EAF object
# This ensures all your linguistic types (Phrases, Words, Note) are preserved
elan_file = pympi.Eaf('/Users/bipu/Desktop/Archiving_work/One speaker template.etf')

# 3. Link the audio file
audio_path = '/Users/bipu/Desktop/Archiving_work/cleaning the room/Song Cleaning-the-room.wav'
if os.path.exists(audio_path):
    # This adds the link so the audio loads when you open ELAN
    elan_file.add_linked_file(audio_path)

# 4. Define the target tier from your template
# Based on your file, the main transcription tier is 'PM_Transcription-txt-cik'
target_tier = 'PM_Transcription-txt-cik'

# 5. Populate the tier with TextGrid intervals
for interval in tg_tier:
    start = int(interval.minTime * 1000) 
    end = int(interval.maxTime * 1000)
    text = interval.mark.strip()
    
    if text:
        elan_file.add_annotation(target_tier, start, end, text)

# 6. Save as a new ELAN file (.eaf)
elan_file.to_file('cleaning-the-room.eaf')

print("Success! Open 'cleaning-the-room.eaf' to see your transcript and audio synced.")