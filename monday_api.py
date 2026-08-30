import os
import requests
from dotenv import load_dotenv

URL = "https://api.monday.com/v2"


def get_board_data(board_id):
    """
    Fetches both column metadata (id -> human readable title) and items page from Monday.com board.
    Supports local .env as well as Streamlit Cloud st.secrets.
    """
    load_dotenv(override=True)
    api_token = os.getenv("MONDAY_API_TOKEN")

    # Fallback to Streamlit Cloud Secrets if os.getenv is None
    if not api_token:
        try:
            import streamlit as st
            api_token = st.secrets.get("MONDAY_API_TOKEN")
        except Exception:
            pass

    headers = {
        "Authorization": api_token,
        "Content-Type": "application/json",
        "API-Version": "2023-10"
    }


    query = """
    query ($board_id: ID!) {
      boards(ids: [$board_id]) {
        id
        name
        columns {
          id
          title
          type
        }
        items_page(limit: 500) {
          items {
            id
            name
            column_values {
              id
              text
              value
            }
          }
        }
      }
    }
    """

    response = requests.post(
        URL,
        json={
            "query": query,
            "variables": {
                "board_id": str(board_id)
            }
        },
        headers=headers
    )

    if response.status_code != 200:
        raise Exception(f"Monday API returned status code {response.status_code}: {response.text}")

    data = response.json()
    if "errors" in data:
        raise Exception(f"Monday API Error: {data['errors']}")

    return data


# Backward compatibility alias
def get_board_items(board_id):
    return get_board_data(board_id)
