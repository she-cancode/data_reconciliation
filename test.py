import os
import shutil
from pdf2image import convert_from_path
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"D:\Program Files\Tesseract\tesseract.exe"
def extract_text_from_single_pdf(file_path):
    """
    Uses Poppler to render the PDF into images, then uses Tesseract OCR
    to extract all text into a single string in memory.
    """
    print(f"Processing: {file_path}")
    POPPLER_BIN_PATH = r"C:\ProgramData\Poppler\poppler-25.12.0\Library\bin"
    # STEP 1: Poppler converts the PDF into a list of images
    # (Note: You must have Poppler installed on your system for this to work)
    pages = convert_from_path(file_path, poppler_path=POPPLER_BIN_PATH)
    
    document_text = ""
    
    # STEP 2: Tesseract OCR scans each image and extracts the text
    for page_number, page_image in enumerate(pages):
        print(f"Running OCR on page {page_number + 1}...")
        text = pytesseract.image_to_string(page_image)
        document_text += text + "\n"
        
    return document_text

# --- TEST RUN ---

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
