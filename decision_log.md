# Skylark Drones - Technical Assignment: Decision Log
**Project**: Monday.com Business Intelligence Agent for Founders  
**Author**: Antigravity AI Pair Programmer  

---

## 1. Key Assumptions Made

1. **Board Data Schema & Dynamic Title Resolution**:
   - **Assumption**: Monday.com board column IDs (`text_mm6qfnrg`, `text_mm6qscj6`) are dynamic hash keys generated upon CSV import.
   - **Implementation**: Instead of hardcoding column hashes, the system dynamically queries Monday.com's GraphQL column metadata schema (`columns { id title type }`) to resolve hashes to human-readable names (`Customer Name Code`, `Serial #`, `Masked Deal value`, `Close Date`).

2. **Cross-Board Linkage Strategy**:
   - **Assumption**: Work Orders are linked to Deals via the `Serial #` column in Work Orders, which matches the `SDPLDEAL-XXX` format referencing Deals.
   - **Implementation**: We perform cross-board joins on `Serial #` to track contract execution, revenue realization, and unbilled revenue against original sales pipeline deals.

3. **Data Messiness & Quality Handling**:
   - **Assumption**: Real-world business data from Monday.com contains missing values, unassigned sectors, and unparsed string numbers (e.g. `"24265.0598"` or `-0.0493`).
   - **Implementation**: We implemented a resilient data cleaner (`data_cleaner.py`) that normalizes currency strings to floats, standardizes dates to ISO format (`YYYY-MM-DD`), maps quarters (`YYYY-Qx`), and generates a **Data Quality Caveat Report** alongside every BI answer.

---

## 2. Trade-Offs Chosen & Rationale

| Trade-Off Choice | Options Considered | Decision Made | Rationale / Why |
| :--- | :--- | :--- | :--- |
| **API Query vs Local Cache** | Live API on every query vs Local SQL/Parquet Cache | **Live API + Cached Session Engine** | Live querying adheres strictly to assignment requirements ("Do not hardcode CSV data. Query dynamically"), while session caching prevents API rate limits during founder chat sessions. |
| **LLM Query Router vs Full REPL** | Python REPL Code Execution vs Structured Intent Router | **Hybrid BI Engine + Intent Router** | Python REPL code execution can fail or hallucinate code on messy data. A dedicated BI Analytics Engine (`bi_engine.py`) ensures 100% deterministic, accurate financial metrics. |
| **UI Framework** | Next.js / React vs Streamlit | **Streamlit with Custom Styling** | Streamlit provides an out-of-the-box hosted Python environment with conversational chat, metric cards, Plotly charts, and file downloads in a single unified script. |

---

## 3. Interpretation of "Leadership Updates"

**How We Interpreted the Requirement:**
Founders and C-level executives do not need 500 rows of raw data; they need concise, high-signal, executive summaries before board or leadership meetings. 

Our **Leadership Update Generator** synthesizes data into 3 core executive sections:
1. **Sales Pipeline & Funnel**: Total deals count, total pipeline value (INR), win rate %, and top sector revenue breakdowns.
2. **Operations & Financial Realization**: Active work orders count, project completion rate %, total executed contract value, billed revenue vs unbilled revenue (pending billing), and outstanding receivables.
3. **Data Quality & Caveat Disclosures**: Transparent summary of data quality scores and missing field warnings (e.g., deals missing target dates or unassigned sectors), giving executives full trust in the numbers.

---

## 4. What We Would Do Differently With More Time

1. **MCP (Model Context Protocol) Server**:
   - Package the Monday.com API integration as a standard MCP server (`mcp-server-monday`) so any Claude, GPT-4, or Antigravity client can query boards natively.
2. **Automated Anomaly Detection**:
   - Add ML anomaly detection for work orders at risk of delay or deals lingering in pipeline stages longer than standard sales cycle velocity.
3. **Multi-Tenant OAuth**:
   - Implement full OAuth 2.0 flow for Monday.com so any organization can log in with one click without manually pasting `.env` tokens.
