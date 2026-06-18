import os
import re

# Use your actual contracts directory name here
CONTRACTS_DIR = r"D:\Projects\Python\Automation_pipeline\google_extraction\downloaded_contracts"

def sanitize_and_tokenize(text):
    """Converts text to lowercase, replaces punctuation with spaces, and splits into individual words."""
    if not text:
        return []
    # Replace hyphens, underscores, and punctuation with spaces
    cleaned = re.sub(r'[^\w\s]', ' ', text.lower())
    # Split by whitespace to get individual name tokens (removes extra spaces automatically)
    return cleaned.split()

def find_contract_pdf(name, surname):
    """Searches the _contracts directory using flexible token-based matching."""
    if not os.path.exists(CONTRACTS_DIR):
        print(f"Error: Directory {CONTRACTS_DIR} does not exist.")
        return None

    # 1. Break the CSV names down into a single list of individual clean words
    # e.g., "Jean-Claude", "Van Damme" -> ['jean', 'claude', 'van', 'damme']
    search_tokens = sanitize_and_tokenize(name) + sanitize_and_tokenize(surname)

    # Safety check: If both fields are completely empty, don't match every file in the folder
    if not search_tokens:
        return None

    # 2. Scan the directory
    for filename in os.listdir(CONTRACTS_DIR):
        if filename.endswith(".pdf"):
            # Sanitize the filename for a fair comparison
            sanitized_filename = re.sub(r'[^\w\s]', ' ', filename.lower())
            
            # 3. Check if EVERY SINGLE word token from the CSV exists somewhere in the filename
            if all(token in sanitized_filename for token in search_tokens):
                return os.path.join(CONTRACTS_DIR, filename)
                
    return None