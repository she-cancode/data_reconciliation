# Contract OCR & Data Reconciliation Pipeline

An automated batch-processing pipeline designed to scan local PDF contracts, detect missing client fields, and use Optical Character Recognition (OCR) to extract and reconcile the data into a clean CSV format. 

## Features

*   **Intelligent PDF Matching:** Uses flexible, token-based matching to pair incomplete database rows with the correct downloaded PDF contract.
*   **Orientation Correction:** Leverages Tesseract OSD (Orientation and Script Detection) to automatically detect and rotate upside-down or sideways pages before scanning.
*   **Targeted Extraction:** Page-by-page early exit logic ensures the OCR engine stops scanning as soon as all missing fields for a specific client are found, saving processing time.
*   **South African Data Parsers:** Custom RegEx parsers tailored for South African formats, including ID codes, provinces, and physical addresses.
*   **Safe File Handling:** Bypasses OS-level file path errors by dynamically generating temporary, sanitized file copies during processing.

## Prerequisites

To run this pipeline, you will need the following installed on your system:

*   **Python 3.8+**
*   **Tesseract-OCR:** The core optical character recognition engine.
*   **Poppler:** Required for converting PDF documents into renderable images.

### Python Dependencies

Install the required Python packages using pip:

```bash
pip install pytesseract pdf2image


Configuration & Setup
Clone the repository:

   git clone <your-repository-url>
   cd <your-project-directory>
Configure System Paths:
You must point the script to your local installations of Tesseract and Poppler. Open ocr_engine.py (or your environment variables) and ensure the following paths match your system setup:

MY_POPPLER_PATH = r"C:\path\to\poppler\bin"

pytesseract.pytesseract.tesseract_cmd = r"C:\path\to\tesseract.exe"

Set Up Data Directories:

Place your tracker CSV in the project root as Client Information.csv.

Ensure all PDF contracts are downloaded and located in your designated contracts directory. Update CONTRACTS_DIR in file_searcher.py to point to this folder.

Usage
Run the main pipeline execution script to process the top incomplete rows:

python main.py

The system will dispatch the workload across concurrent workers and generate a brand new extracted_results.csv file containing the clean, reconciled data. The original tracker file is never altered.