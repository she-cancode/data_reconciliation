import re
from pdf2image import convert_from_path
import pytesseract

# -> PASTE YOUR HARDCODED PATHS HERE <-
MY_POPPLER_PATH =  r"C:\ProgramData\Poppler\poppler-25.12.0\Library\bin"
pytesseract.pytesseract.tesseract_cmd = r"D:\Program Files\Tesseract\tesseract.exe"

def convert_pdf_to_images(file_path):
    """Converts the PDF to images using Poppler."""
    return convert_from_path(file_path, poppler_path=MY_POPPLER_PATH)

def extract_text_with_osd(page_image):
    """Runs OSD to check orientation, fixes it if needed, then extracts text."""
    try:
        # 1. Run OSD to detect orientation
        osd_data = pytesseract.image_to_osd(page_image)
        
        # 2. Extract the rotation angle using a regular expression
        rotation_match = re.search(r'(?<=Rotate: )\d+', osd_data)
        if rotation_match:
            angle = int(rotation_match.group(0))
            
            # 3. If it's upside down or sideways, rotate it!
            if angle != 0:
                print(f"   -> OSD detected {angle}° rotation. Fixing orientation...")
                # PIL rotates counter-clockwise, so we use negative angle
                page_image = page_image.rotate(-angle, expand=True)
                
    except Exception as e:
        # OSD can fail if there isn't enough text on the page to judge orientation.
        # If it fails, we catch the error and just try standard OCR anyway.
        pass

    # 4. Extract the final text
    return pytesseract.image_to_string(page_image)