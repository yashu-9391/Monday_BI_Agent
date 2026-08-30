# 🛸 Skylark Drones — Monday.com Business Intelligence Agent

An AI-powered Business Intelligence Agent built for founders and executives to query real-world messy data across **Monday.com Deals (Sales Pipeline)** and **Work Orders (Project Execution)** boards in real-time.

---

## 🌟 Key Features

1. **🔌 Dynamic Monday.com API Integration**:
   - Fetches live data directly from Monday.com GraphQL API v2 (`limit: 500`).
   - Automatically queries column metadata (`columns { id title type }`) to resolve hash keys (`text_mm6qfnrg`) to human-readable names (`Customer Name Code`, `Serial #`, `Deal Value`).

2. **🛡️ Data Resilience & Quality Normalization**:
   - Normalizes messy currency values, floats, and date formats (`YYYY-MM-DD`, `YYYY-Qx`).
   - Generates automated **Data Quality Caveat Reports** highlighting missing deal amounts, unassigned sectors, or unbilled orders.

3. **💬 Conversational AI Agent**:
   - Natural language query interface for founders (e.g., *"How is our pipeline looking for energy sector this quarter?"* or *"What is our total unbilled revenue?"*).

4. **📝 Leadership Update Generator**:
   - One-click executive update briefing formatted for founder updates, board meetings, and leadership Syncs. Includes download support (`.md`).

5. **📊 Executive BI Dashboard**:
   - Interactive Streamlit Web UI with KPI metric cards, Plotly charts (Sector Breakdown, Project Status Distribution, Billed vs Unbilled Revenue), and raw dataset inspection.

---

## 🏗️ Architecture Overview

```
                 +-----------------------+
                 |   Monday.com API v2   |
                 +-----------+-----------+
                             |
                             v
                 +-----------------------+
                 |     monday_api.py     |
                 | (Dynamic Schema Query)|
                 +-----------+-----------+
                             |
                             v
                 +-----------------------+
                 |    data_cleaner.py    |
                 | (Resilience & Quality)|
                 +-----------+-----------+
                             |
                             v
                 +-----------------------+
                 |     bi_engine.py      |
                 | (Analytics & Joins)   |
                 +-----------+-----------+
                             |
             +---------------+---------------+
             |                               |
             v                               v
 +-----------------------+       +-----------------------+
 |       agent.py        |       |        app.py         |
 | (Conversational Agent)|       | (Streamlit Dashboard) |
 +-----------------------+       +-----------------------+
```

---

## 🚀 Setup & Installation Instructions

### 1. Prerequisites
- Python 3.10 or higher
- A Monday.com API Token

### 2. Clone / Extract Repository
```bash
cd Monday_BI_Agent
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create or edit the `.env` file in the project root:
```env
MONDAY_API_TOKEN=your_monday_api_token_here
```

### 5. Run the Application
Launch the interactive Web UI and AI agent:
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 📋 Monday.com Configuration Guide

To set up your Monday.com workspace to work seamlessly with this agent:

1. **Create Board 1: Deals Board**
   - Import `Deal funnel Data.xlsx` as a new board in Monday.com.
   - Default Board ID configured in code: `5030968393` (or update in `bi_engine.py`).

2. **Create Board 2: Work Orders Board**
   - Import `Work_Order_Tracker Data.xlsx` as a new board in Monday.com.
   - Default Board ID configured in code: `5030968016` (or update in `bi_engine.py`).

3. **Column Mapping Notice**:
   - The agent automatically resolves column title mappings dynamically from Monday.com's metadata schema, so no manual renaming of hash IDs is required!

---

## 📄 Deliverables Summary
- `app.py`: Streamlit Executive Dashboard & Chat Interface
- `monday_api.py`: Dynamic GraphQL query integration
- `data_cleaner.py`: Resilience & data quality report generator
- `bi_engine.py`: BI analytics engine & cross-board linkage
- `agent.py`: Conversational AI query engine
- `decision_log.md`: 2-page technical decision log
- `README.md`: Setup instructions & architecture documentation
