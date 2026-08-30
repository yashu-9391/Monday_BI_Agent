# Analysis module for transforming Monday.com API responses into Pandas DataFrames
import pandas as pd

def parse_board_items(api_response):
    """
    Transforms raw Monday.com GraphQL API response into a clean Pandas DataFrame.
    Extracts item name and column text values.
    """
    boards = api_response.get("data", {}).get("boards", [])
    if not boards:
        return pd.DataFrame()
    
    items = boards[0].get("items_page", {}).get("items", [])
    parsed_rows = []
    
    for item in items:
        row = {"Item ID": item.get("id"), "Name": item.get("name")}
        for col in item.get("column_values", []):
            col_id = col.get("id")
            text_val = col.get("text")
            row[col_id] = text_val
        parsed_rows.append(row)
        
    return pd.DataFrame(parsed_rows)
