import csv
import os

CSV_FILE_PATH = "Client Information.csv"
OUTPUT_FILE_PATH = "extracted_results.csv"  # The brand new destination file

def get_top_10_incomplete_rows():
    """Reads the tracker and isolates the top 10 rows based on specific target fields."""
    incomplete_rows = []
    NULL_REPRESENTATIONS = {"", "nan", "null", "none", "n/a", "na", "unknown"}
    
    if not os.path.exists(CSV_FILE_PATH):
        print(f"Error: Tracker file {CSV_FILE_PATH} not found.")
        return []

    with open(CSV_FILE_PATH, mode='r', encoding='utf-8', errors='ignore') as file:
        reader = csv.DictReader(file, delimiter=';')
        
        for row in reader:
            # 1. Map out your core target fields and evaluate if they are null
            field_status = {
                key: (row.get(key) is None or str(row.get(key)).strip() == "" or str(row.get(key)).strip().lower() in NULL_REPRESENTATIONS)
                for key in [
                    'date_of_birth', 'gender', 'marital_status_id', 'marital_status',
                    'unit', 'complex', 'street_number', 'street_name', 'suburb',
                    'province', 'province_id', 'first_issue_date', 'issue_date',
                    'license_expiry_date', 'license_number', 'code'
                ]
            }

            # 2. Build the precise list of fields we actually WANT to look for
            missing_to_find = []
            
            # Standard single fields
            for field in ['date_of_birth', 'gender', 'unit', 'complex', 'street_number', 
                          'street_name', 'suburb', 'first_issue_date', 'issue_date', 
                          'license_expiry_date', 'license_number', 'code']:
                if field_status.get(field):
                    missing_to_find.append(field)
            
            # Rule: Only look for marital status fields if BOTH are missing
            if field_status.get('marital_status_id') and field_status.get('marital_status'):
                missing_to_find.append('marital_status_id')
                missing_to_find.append('marital_status')
                
            # Rule: Only look for province fields if BOTH are missing
            if field_status.get('province') and field_status.get('province_id'):
                missing_to_find.append('province')
                missing_to_find.append('province_id')

            # 3. If there are valid targeted missing fields, queue the contract
            if missing_to_find:
                incomplete_rows.append({
                    "Name": row.get("first_name", ""),
                    "Surname": row.get("last_name", ""),
                    "missing_fields": missing_to_find,
                    "original_row": row
                })
                
            if len(incomplete_rows) == 10:
                break
                
    return incomplete_rows


def push_results_to_new_csv(batch_results):
    """
    Appends or writes extraction results into a completely separate output file,
    ensuring we do not touch or alter the original tracker data.
    """
    # Define the precise column layout for the new file
    output_headers = [
        "first_name", "last_name", "extraction_status",
        "date_of_birth", "gender", "marital_status_id", "marital_status",
        "unit", "complex", "street_number", "street_name", "suburb", 
        "province", "province_id", "first_issue_date", "issue_date", 
        "license_expiry_date", "license_number", "code"
    ]
    
    file_exists = os.path.exists(OUTPUT_FILE_PATH)
    
    with open(OUTPUT_FILE_PATH, mode='a', newline='', encoding='utf-8', errors='ignore') as file:
        writer = csv.DictWriter(file, fieldnames=output_headers, delimiter=';')
        
        # If it's a freshly created file, initialize headers
        if not file_exists:
            writer.writeheader()
            
        for result in batch_results:
            client = result['client']
            surname = result['surname']
            status = result['status']
            found_data = result['data'] if result['data'] else {}
            
            # Prepare a clean dictionary structured exactly to match the output columns
            output_row = {
                "first_name": client,
                "last_name": surname,
                "extraction_status": status,
                "date_of_birth": found_data.get("date_of_birth", ""),
                "gender": found_data.get("gender", ""),
                "marital_status_id": found_data.get("marital_status_id", ""),
                "marital_status": found_data.get("marital_status", ""),
                "unit": found_data.get("unit", ""),
                "complex": found_data.get("complex", ""),
                "street_number": found_data.get("street_number", ""),
                "street_name": found_data.get("street_name", ""),
                "suburb": found_data.get("suburb", ""),
                "province": found_data.get("province", ""),
                "province_id": found_data.get("province_id", ""),
                "first_issue_date": found_data.get("first_issue_date", ""),
                "issue_date": found_data.get("issue_date", ""),
                "license_expiry_date": found_data.get("license_expiry_date", ""),
                "license_number": found_data.get("license_number", ""),
                "code": found_data.get("code", "")
            }
            writer.writerow(output_row)
            
    print(f"[DATABASE LAYER] Batch written cleanly to new file: {OUTPUT_FILE_PATH}")