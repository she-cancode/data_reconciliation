"""
SA-Specific Data Parsers for PDF Extraction
============================================
Extracts: DOB, Gender, First Issue Date, Expiry Date, Code, Physical Address
"""
import re
from typing import Dict, Optional, Tuple


def parse_date_of_birth(text: str) -> Optional[str]:
    """
    Extract Date of Birth from text.
    Formats: DD/MM/YYYY, DD-MM-YYYY, DD Month YYYY, YYYY-MM-DD
    Also checks for anchors like "Date of Birth:", "DOB:", "Birth Date:"
    """
    # Pattern 1: Anchor-based (most reliable)
    anchor_patterns = [
        r'(?:Date\s*of\s*Birth|DOB|Birth\s*Date)\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(?:Date\s*of\s*Birth|DOB|Birth\s*Date)\s*[:\-]?\s*(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
    ]
    
    for pattern in anchor_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return normalize_date(match.group(1))
    
    # Pattern 2: Standalone date patterns (fallback)
    standalone_patterns = [
        r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b',
        r'\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b',
    ]
    
    for pattern in standalone_patterns:
        matches = re.findall(pattern, text)
        for date_str in matches:
            normalized = normalize_date(date_str)
            if normalized and is_valid_dob(normalized):
                return normalized
    
    return None


def parse_gender(text: str) -> Optional[str]:
    """
    Extract Gender from text.
    Looks for: Male, Female, M, F
    """
    # Anchor-based extraction
    pattern = r'(?:Gender|Sex)\s*[:\-]?\s*(Male|Female|M|F)'
    match = re.search(pattern, text, re.IGNORECASE)
    
    if match:
        value = match.group(1).strip().upper()
        if value in ['M', 'MALE']:
            return 'Male'
        elif value in ['F', 'FEMALE']:
            return 'Female'
    
    # Fallback: search for standalone Male/Female near identity context
    if re.search(r'\b(Male|Female)\b', text, re.IGNORECASE):
        if 'Male' in text or 'male' in text.lower():
            return 'Male'
        elif 'Female' in text or 'female' in text.lower():
            return 'Female'
    
    return None


def parse_first_issue_date(text: str) -> Optional[str]:
    """
    Extract First Issue Date (often under Driver Details or License Info).
    Anchors: "First Issue Date", "First Issued", "Date First Issued"
    """
    anchor_patterns = [
        r'(?:First\s*Issue\s*Date|First\s*Issued|Date\s*First\s*Issued)\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(?:First\s*Issue\s*Date|First\s*Issued|Date\s*First\s*Issued)\s*[:\-]?\s*(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
    ]
    
    for pattern in anchor_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return normalize_date(match.group(1))
    
    return None


def parse_issue_date(text: str) -> Optional[str]:
    """
    Extract Issue Date (current license issue date).
    Anchors: "Issue Date", "Date Issued", "Issued On"
    """
    anchor_patterns = [
        r'(?:Issue\s*Date|Date\s*Issued|Issued\s*On)\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(?:Issue\s*Date|Date\s*Issued|Issued\s*On)\s*[:\-]?\s*(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
    ]
    
    for pattern in anchor_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return normalize_date(match.group(1))
    
    return None


def parse_expiry_date(text: str) -> Optional[str]:
    """
    Extract Expiry Date (license expiry).
    Anchors: "Expiry Date", "Expires", "Expiry", "Valid Until"
    """
    anchor_patterns = [
        r'(?:Expiry\s*Date|Expires|Expiry|Valid\s*Until)\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(?:Expiry\s*Date|Expires|Expiry|Valid\s*Until)\s*[:\-]?\s*(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
    ]
    
    for pattern in anchor_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return normalize_date(match.group(1))
    
    return None


def parse_code(text: str) -> Optional[str]:
    """
    Extract Code (License Code, ID Code, or Reference Code).
    Anchors: "Code", "Licence Code", "License Code", "Ref Code"
    """
    anchor_patterns = [
        r'(?:Code|Licence\s*Code|License\s*Code|Ref\s*Code)\s*[:\-]?\s*([A-Za-z0-9\-]+)',
    ]
    
    for pattern in anchor_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = match.group(1).strip()
            # Filter out very short or invalid codes
            if len(value) >= 2 and len(value) <= 20:
                return value
    
    return None


def parse_physical_address(text: str) -> Dict[str, Optional[str]]:
    """
    Extract Physical Address broken into components:
    - Street Number
    - Street Name
    - Suburb
    - Province
    
    Returns a dictionary with these keys.
    """
    result = {
        'street_number': None,
        'street_name': None,
        'suburb': None,
        'province': None
    }
    
    # SA Provinces
    sa_provinces = [
        'Gauteng', 'Western Cape', 'Eastern Cape', 'KwaZulu-Natal', 'KZN',
        'Free State', 'North West', 'Limpopo', 'Mpumalanga', 'Northern Cape'
    ]
    
    # 1. Extract Province
    for province in sa_provinces:
        if re.search(rf'\b{re.escape(province)}\b', text, re.IGNORECASE):
            result['province'] = province
            break
    
    # 2. Extract Street Number (usually 1-4 digits at the start of an address)
    street_num_pattern = r'(?:Address|Residential|Physical)\s*[:\-]?\s*(\d{1,4})\s+'
    match = re.search(street_num_pattern, text, re.IGNORECASE)
    if match:
        result['street_number'] = match.group(1)
    
    # 3. Extract Street Name (follows street number, ends with street type)
    street_types = r'(?:Street|St|Road|Rd|Avenue|Ave|Drive|Dr|Lane|Ln|Way|Close|Crescent|Cres|Court|Ct|Place|Pl|Boulevard|Blvd)'
    street_name_pattern = rf'\d+\s+([A-Za-z\s]+?){street_types}'
    match = re.search(street_name_pattern, text, re.IGNORECASE)
    if match:
        result['street_name'] = match.group(1).strip()
    
    # 4. Extract Suburb (often after street, before province)
    # Pattern: Street Type, Suburb, Province
    suburb_pattern = rf'{street_types}\s*,?\s*([A-Za-z\s]+?)\s*,?\s*({"|".join(sa_provinces)})'
    match = re.search(suburb_pattern, text, re.IGNORECASE)
    if match:
        result['suburb'] = match.group(1).strip()
    
    # Alternative: Look for "Suburb:" anchor
    suburb_anchor = r'(?:Suburb|Area|Neighbourhood)\s*[:\-]?\s*([A-Za-z\s]+)'
    match = re.search(suburb_anchor, text, re.IGNORECASE)
    if match and not result['suburb']:
        result['suburb'] = match.group(1).strip()
    
    return result


def normalize_date(date_str: str) -> Optional[str]:
    """
    Normalize various date formats to YYYY-MM-DD.
    Handles: DD/MM/YYYY, DD-MM-YYYY, YYYY-MM-DD, YYYY/MM/DD
    """
    if not date_str:
        return None
    
    # Try DD/MM/YYYY or DD-MM-YYYY
    match = re.match(r'(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})', date_str)
    if match:
        day, month, year = match.groups()
        year = int(year)
        if year < 100:
            year += 2000 if year < 50 else 1900
        try:
            # Validate date
            from datetime import datetime
            datetime(year, int(month), int(day))
            return f"{year}-{int(month):02d}-{int(day):02d}"
        except ValueError:
            pass
    
    # Try YYYY-MM-DD or YYYY/MM/DD
    match = re.match(r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})', date_str)
    if match:
        year, month, day = match.groups()
        try:
            from datetime import datetime
            datetime(int(year), int(month), int(day))
            return f"{year}-{int(month):02d}-{int(day):02d}"
        except ValueError:
            pass
    
    return None


def is_valid_dob(date_str: str) -> bool:
    """
    Check if a date is a plausible Date of Birth (1920-2010).
    """
    if not date_str:
        return False
    
    try:
        year = int(date_str.split('-')[0])
        return 1920 <= year <= 2010
    except (ValueError, IndexError):
        return False


def parse_all_fields(text: str, missing_fields: list) -> Dict[str, Optional[str]]:
    """
    Master parser function. Extracts all missing fields from text.
    
    Args:
        text: The extracted text from the PDF page
        missing_fields: List of field names to extract
    
    Returns:
        Dictionary of {field_name: extracted_value}
    """
    results = {}
    
    field_parsers = {
        'date_of_birth': parse_date_of_birth,
        'dob': parse_date_of_birth,
        'Date of Birth': parse_date_of_birth,
        'gender': parse_gender,
        'Gender': parse_gender,
        'sex': parse_gender,
        'first_issue_date': parse_first_issue_date,
        'First Issue Date': parse_first_issue_date,
        'issue_date': parse_issue_date,
        'Issue Date': parse_issue_date,
        'expiry_date': parse_expiry_date,
        'Expiry Date': parse_expiry_date,
        'code': parse_code,
        'Code': parse_code,
        'license_code': parse_code,
    }
    
    for field in missing_fields:
        if field in field_parsers:
            value = field_parsers[field](text)
            if value:
                results[field] = value
    
    # Handle address as a special case (returns multiple sub-fields)
    address_fields = ['street_number', 'street_name', 'suburb', 'province', 'physical_address', 'address']
    if any(f in missing_fields for f in address_fields):
        address_data = parse_physical_address(text)
        for key, value in address_data.items():
            if value and key in missing_fields:
                results[key] = value
    
    return results