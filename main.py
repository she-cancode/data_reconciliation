import os
import shutil
import concurrent.futures
from db_manager import get_top_10_incomplete_rows, push_results_to_new_csv
from file_searcher import find_contract_pdf
from ocr_engine import convert_pdf_to_images, extract_text_with_osd
from parser import parse_all_fields

def process_single_contract(row_data):
    """The function assigned to each worker."""
    client_name = row_data['Name']
    client_surname = row_data['Surname']
    missing_fields = row_data['missing_fields'][:] # Create a copy so we can modify it
    found_data = {}

    print(f"[{client_name}] Starting extraction. Missing: {missing_fields}")

    # 1. Locate the file
    original_pdf_path = find_contract_pdf(client_name, client_surname)
    if not original_pdf_path:
        return {"status": "Not Found", "client": client_name, "surname": client_surname, "data": {}}

    # 2. Implement the Safe File Trick (bypass Windows hashtag/space errors)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    safe_temp_file = os.path.join(current_dir, f"temp_{client_name.replace(' ', '')}.pdf")
    
    try:
        shutil.copy2(original_pdf_path, safe_temp_file)
        
        # 3. Convert to images
        pages = convert_pdf_to_images(safe_temp_file)
        
        # 4. Page-by-page early exit loop
        for page_num, page_image in enumerate(pages):
            if not missing_fields:
                print(f"[{client_name}] SUCCESS! All fields found. Exiting document early.")
                break 
                
            print(f"[{client_name}] Scanning page {page_num + 1}...")
            page_text = extract_text_with_osd(page_image)
            
            # 5. Search for missing fields using the new parser
            extracted = parse_all_fields(page_text, missing_fields)
            
            # Update found_data and remove found fields from missing list
            fields_to_remove = []
            for field, value in extracted.items():
                if value:
                    print(f"[{client_name}] -> Found {field}: {value}")
                    found_data[field] = value
                    if field in missing_fields:
                        fields_to_remove.append(field)
                    
            # Update the missing list for the next page
            for field in fields_to_remove:
                missing_fields.remove(field)

    finally:
        # Always clean up the temp file
        if os.path.exists(safe_temp_file):
            os.remove(safe_temp_file)

    return {"status": "Success", "client": client_name, "surname": client_surname, "data": found_data}

if __name__ == "__main__":
    print("Initializing Pipeline...")
    rows_to_process = get_top_10_incomplete_rows()
    
    if not rows_to_process:
        print("No incomplete rows found in CSV.")
        exit()

    # Launch the 2 workers
    print(f"Dispatching {len(rows_to_process)} contracts to 2 workers...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(process_single_contract, rows_to_process))
        
    # Reconcile Results - Push to NEW CSV
    print("\n--- PIPELINE COMPLETE ---")
    push_results_to_new_csv(results)