import os
import re

# UPDATE THIS PATH to where your PDFs are located
CONTRACTS_DIR = r"D:\Projects\Python\Automation_pipeline\google_extraction\downloaded_contracts"

def sanitize_and_tokenize(text):
    """Converts text to lowercase, replaces punctuation with spaces, and splits into individual words."""
    if not text:
        return []
    # Replace hyphens, underscores, and punctuation with spaces
    cleaned = re.sub(r'[^\w\s]', ' ', text.lower())
    # Split by whitespace to get individual name tokens
    return cleaned.split()

def find_contract_pdf(name, surname):
    """Searches the contracts directory using flexible token-based matching."""
    
    # 1. Check if directory exists
    if not os.path.exists(CONTRACTS_DIR):
        print(f"[ERROR] Directory does not exist: {CONTRACTS_DIR}")
        return None

    # 2. Break the CSV names down into tokens
    # e.g., "Jean-Claude", "Van Damme" -> ['jean', 'claude', 'van', 'damme']
    search_tokens = sanitize_and_tokenize(name) + sanitize_and_tokenize(surname)

    if not search_tokens:
        print(f"[WARNING] No search tokens for {name} {surname}")
        return None

    # 3. Scan the directory
    # DEBUG: Print what we are looking for
    print(f"[SEARCH] Looking for tokens: {search_tokens} in {CONTRACTS_DIR}")

    for filename in os.listdir(CONTRACTS_DIR):
        if filename.endswith(".pdf"):
            # Sanitize the filename for a fair comparison
            sanitized_filename = re.sub(r'[^\w\s]', ' ', filename.lower())
            
            # Check if EVERY SINGLE word token from the CSV exists in the filename
            if all(token in sanitized_filename for token in search_tokens):
                print(f"[FOUND] Matched '{filename}' for {name} {surname}")
                return os.path.join(CONTRACTS_DIR, filename)
                
    print(f"[NOT FOUND] No PDF found for {name} {surname}")
    return None