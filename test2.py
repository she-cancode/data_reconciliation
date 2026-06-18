from pdf2image import convert_from_path
import pytesseract
from pytesseract import Output
from PIL import Image
import os
import shutil


pytesseract.pytesseract.tesseract_cmd = r"D:\Program Files\Tesseract\tesseract.exe"

def extract_text_from_single_pdf(file_path):
    print(f"Processing: {file_path}")
    POPPLER_BIN_PATH = r"C:\ProgramData\Poppler\poppler-25.12.0\Library\bin"
    pages = convert_from_path(file_path, poppler_path=POPPLER_BIN_PATH)
    document_text = ""
    
    for page_number, page_image in enumerate(pages):
        print(f"Checking orientation for page {page_number + 1}...")
        
        # STEP 1: Detect Orientation
        try:
            # OSD analyzes the image and returns a dictionary with rotation data
            osd_data = pytesseract.image_to_osd(page_image, output_type=Output.DICT)
            rotation_angle = osd_data['rotate']
            
            # STEP 2: Correct Orientation (if it's not already 0/upright)
            if rotation_angle != 0:
                print(f"Page is rotated. Correcting by {rotation_angle} degrees...")
                # PIL rotates counter-clockwise, so we use a negative angle to fix it
                # expand=True ensures the image corners aren't cut off during rotation
                page_image = page_image.rotate(-rotation_angle, expand=True)
                
        except Exception as e:
            # OSD will sometimes fail if a page is completely blank or has very little text.
            # We use a try/except block so the pipeline doesn't crash if it can't guess the angle.
            print("Could not detect orientation with confidence. Proceeding as is.")
        
        # STEP 3: Run OCR on the newly straightened image
        print("Running OCR text extraction...")
        text = pytesseract.image_to_string(page_image)
        document_text += text + "\n"
        
    return document_text
current_dir = os.path.dirname(os.path.abspath(__file__))
original_target_file = os.path.join(current_dir, "test_dummy_contract.pdf")

# 1. Define a "safe" temporary filename with no spaces or special characters
safe_temp_file = os.path.join(current_dir, "temp_processing_file.pdf")

try:
    # 2. Copy the original file to the safe filename
    shutil.copy2(original_target_file, safe_temp_file)
    print("Created safe temporary file for Poppler...")

    # 3. Pass the SAFE file to your function
    test_document_text = extract_text_from_single_pdf(safe_temp_file)
    print(test_document_text)

except Exception as e:
    print(f"An error occurred: {e}")

finally:
    # 4. Clean up: Delete the temporary file so it doesn't clutter your folder
    if os.path.exists(safe_temp_file):
        os.remove(safe_temp_file)
        print("Cleaned up temporary file.")
