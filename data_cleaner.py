import pandas as pd
import numpy as np
import re

def clean_numeric(val):
    """Safely converts string/object numbers into floats."""
    if pd.isna(val) or val is None or val == "":
        return np.nan
    if isinstance(val, (int, float)):
        return float(val)
    # Remove currency symbols, commas, spaces
    cleaned = re.sub(r'[^\d\.\-]', '', str(val))
    try:
        return float(cleaned) if cleaned != '' else np.nan
    except ValueError:
        return np.nan

def clean_date(val):
    """Safely parses dates into ISO string (YYYY-MM-DD) or NaN."""
    if pd.isna(val) or val is None or val == "":
        return np.nan
    try:
        dt = pd.to_datetime(val, errors='coerce')
        if pd.isna(dt):
            return np.nan
        return dt.strftime('%Y-%m-%d')
    except Exception:
        return np.nan

def extract_quarter(date_str):
    """Extracts YYYY-Qx from YYYY-MM-DD date string."""
    if pd.isna(date_str) or not date_str:
        return "Unknown Quarter"
    try:
        dt = pd.to_datetime(date_str)
        return f"{dt.year}-Q{dt.quarter}"
    except Exception:
        return "Unknown Quarter"

def process_monday_board(api_response):
    """
    Transforms Monday.com GraphQL API response into a cleaned Pandas DataFrame 
    with resolved human-readable column titles.
    """
    boards = api_response.get("data", {}).get("boards", [])
    if not boards:
        return pd.DataFrame(), {}
    
    board = boards[0]
    board_name = board.get("name", "Board")
    
    # Build column ID -> Title mapping
    col_mapping = {'id': 'Item ID', 'name': 'Name'}
    for col in board.get("columns", []):
        col_mapping[col['id']] = col['title']
    
    items = board.get("items_page", {}).get("items", [])
    raw_rows = []
    
    for item in items:
        row = {'Item ID': item.get("id"), 'Name': item.get("name")}
        for cv in item.get("column_values", []):
            cid = cv.get("id")
            title = col_mapping.get(cid, cid)
            text_val = cv.get("text")
            # If text is empty, check raw value if available
            if (text_val is None or text_val == "") and cv.get("value"):
                text_val = cv.get("value").replace('"', '')
            row[title] = text_val
        raw_rows.append(row)
        
    df = pd.DataFrame(raw_rows)
    return df, col_mapping

def clean_deals_data(df):
    """
    Normalizes Deals DataFrame (Sales Pipeline).
    """
    if df.empty:
        return df, {"total_rows": 0, "caveats": ["Deals board is empty."]}
    
    df = df.copy()
    
    # Identify numeric columns
    numeric_cols = [
        'Masked Deal value', 'Closure Probability'
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = df[col].apply(clean_numeric)
            
    # Clean dates
    date_cols = ['Close Date (A)', 'Tentative Close Date', 'Created Date', 'Date']
    for col in date_cols:
        if col in df.columns:
            df[col] = df[col].apply(clean_date)
            
    # Quarter tagging
    target_date_col = 'Close Date (A)' if 'Close Date (A)' in df.columns else 'Tentative Close Date'
    if target_date_col in df.columns:
        df['Close Quarter'] = df[target_date_col].apply(extract_quarter)
    else:
        df['Close Quarter'] = "Unknown Quarter"
        
    # Harmonize Sector/Service
    if 'Sector/service' in df.columns:
        df['Sector/service'] = df['Sector/service'].fillna('Unspecified Sector').str.strip()
        
    # Harmonize Deal Status
    if 'Deal Status' in df.columns:
        df['Deal Status'] = df['Deal Status'].fillna('Open').str.strip()
    elif 'Status' in df.columns:
        df['Deal Status'] = df['Status'].fillna('Open').str.strip()
        
    # Data Quality Caveats Report
    caveats = []
    total_rows = len(df)
    
    if 'Masked Deal value' in df.columns:
        missing_values = df['Masked Deal value'].isna().sum()
        if missing_values > 0:
            caveats.append(f"{missing_values}/{total_rows} deals ({missing_values/total_rows:.1%}) have missing deal values.")
            
    if 'Sector/service' in df.columns:
        missing_sector = (df['Sector/service'] == 'Unspecified Sector').sum()
        if missing_sector > 0:
            caveats.append(f"{missing_sector}/{total_rows} deals have unassigned sectors.")
            
    if target_date_col in df.columns:
        missing_dates = df[target_date_col].isna().sum()
        if missing_dates > 0:
            caveats.append(f"{missing_dates}/{total_rows} deals have missing target close dates.")

    quality_report = {
        "board_type": "Deals",
        "total_rows": total_rows,
        "caveats": caveats,
        "quality_score": round(100 - (len(caveats) * 10), 1)
    }
    
    return df, quality_report

def clean_work_orders_data(df):
    """
    Normalizes Work Orders DataFrame (Project Execution).
    """
    if df.empty:
        return df, {"total_rows": 0, "caveats": ["Work Orders board is empty."]}
    
    df = df.copy()
    
    # Identify financial & quantity numeric columns
    numeric_cols = [
        'Amount in Rupees (Excl of GST) (Masked)',
        'Amount in Rupees (Incl of GST) (Masked)',
        'Billed Value in Rupees (Excl of GST.) (Masked)',
        'Billed Value in Rupees (Incl of GST.) (Masked)',
        'Collected Amount in Rupees (Incl of GST.) (Masked)',
        'Amount to be billed in Rs. (Exl. of GST) (Masked)',
        'Amount to be billed in Rs. (Incl. of GST) (Masked)',
        'Amount Receivable (Masked)',
        'Quantities as per PO',
        'Quantity billed (till date)',
        'Balance in quantity'
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = df[col].apply(clean_numeric)
            
    # Standardize dates
    date_cols = ['Due date', 'Date of PO/LOI', 'Probable Start Date', 'Probable End Date', 'Last invoice date', 'Collection Date']
    for col in date_cols:
        if col in df.columns:
            df[col] = df[col].apply(clean_date)
            
    # Harmonize Sector & Status
    if 'Sector' in df.columns:
        df['Sector'] = df['Sector'].fillna('Unspecified Sector').str.strip()
    if 'Status' in df.columns:
        df['Status'] = df['Status'].fillna('Unknown Status').str.strip()
    if 'Nature of Work' in df.columns:
        df['Nature of Work'] = df['Nature of Work'].fillna('Standard Project').str.strip()

    # Data Quality Caveats Report
    caveats = []
    total_rows = len(df)
    
    contract_val_col = 'Amount in Rupees (Excl of GST) (Masked)'
    if contract_val_col in df.columns:
        missing_amount = df[contract_val_col].isna().sum()
        if missing_amount > 0:
            caveats.append(f"{missing_amount}/{total_rows} work orders have missing contract amounts.")
            
    if 'Status' in df.columns:
        unassigned_status = (df['Status'] == 'Unknown Status').sum()
        if unassigned_status > 0:
            caveats.append(f"{unassigned_status}/{total_rows} work orders have unassigned status.")
            
    if 'Serial #' in df.columns:
        missing_deal_ref = df['Serial #'].isna().sum()
        if missing_deal_ref > 0:
            caveats.append(f"{missing_deal_ref}/{total_rows} work orders lack a Deal Serial # reference.")

    quality_report = {
        "board_type": "Work Orders",
        "total_rows": total_rows,
        "caveats": caveats,
        "quality_score": round(100 - (len(caveats) * 10), 1)
    }
    
    return df, quality_report
