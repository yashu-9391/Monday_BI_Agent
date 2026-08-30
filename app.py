import streamlit as st
import pandas as pd
import plotly.express as px
from bi_engine import MondayBIEngine
from agent import FounderBIAgent

# Page Configuration
st.set_page_config(
    page_title="Skylark Drones - Monday BI Agent",
    page_icon="🛸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Design
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.0rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 1.2rem;
        text-align: center;
    }
    .metric-title {
        font-size: 0.85rem;
        color: #64748B;
        font-weight: 600;
        text-transform: uppercase;
    }
    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #0F172A;
        margin-top: 0.3rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding-top: 10px;
        padding-bottom: 10px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Initialize BI Engine and Agent in Session State
@st.cache_resource(show_spinner="Syncing live data from Monday.com...")
def get_bi_agent():
    agent = FounderBIAgent()
    agent.ensure_loaded()
    return agent

try:
    agent = get_bi_agent()
    engine = agent.engine
except Exception as e:
    st.error(f"Error connecting to Monday.com API: {e}")
    st.info("Please check your MONDAY_API_TOKEN in .env")
    st.stop()

# Header Banner
st.markdown('<div class="main-header">🛸 Skylark Drones BI Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Founder-Level Executive Business Intelligence & Live Monday.com Integration</div>', unsafe_allow_html=True)

# Top Bar Metrics
pipe_summary = engine.get_pipeline_summary()
ops_summary = engine.get_operations_summary()
cross_summary = engine.get_cross_board_insights()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(
        f'<div class="metric-card"><div class="metric-title">Pipeline Value</div>'
        f'<div class="metric-value">Rs. {pipe_summary.get("total_pipeline_value_inr", 0)/1e7:.2f} Cr</div></div>',
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        f'<div class="metric-card"><div class="metric-title">Active Work Orders</div>'
        f'<div class="metric-value">{ops_summary.get("total_orders", 0)}</div></div>',
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        f'<div class="metric-card"><div class="metric-title">Billed Revenue</div>'
        f'<div class="metric-value">Rs. {ops_summary.get("total_billed_val_inr", 0)/1e7:.2f} Cr</div></div>',
        unsafe_allow_html=True
    )

with col4:
    st.markdown(
        f'<div class="metric-card"><div class="metric-title">Project Completion</div>'
        f'<div class="metric-value">{ops_summary.get("completion_rate_percent", 0)}%</div></div>',
        unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# Navigation Tabs
tab_chat, tab_dash, tab_leadership, tab_data = st.tabs([
    "💬 Conversational AI Agent",
    "📊 Executive BI Dashboard",
    "📝 Leadership Updates",
    "🛡️ Data Resilience & Integrity"
])

# ----------------------------------------------------
# TAB 1: CONVERSATIONAL AI CHAT
# ----------------------------------------------------
with tab_chat:
    st.subheader("Talk to your Monday.com BI Assistant")
    st.caption("Ask founder-level questions about sales pipeline, work order delays, sector revenue, or data caveats.")

    # Suggested Prompts
    st.write("**Suggested Founder Queries:**")
    prompt_cols = st.columns(4)
    suggested_query = None

    if prompt_cols[0].button("📈 Pipeline Overview"):
        suggested_query = "How is our sales pipeline looking?"
    if prompt_cols[1].button("⛏️ Mining & Renewables Sector"):
        suggested_query = "Show me performance for Mining and Renewables sectors"
    if prompt_cols[2].button("💰 Unbilled & Receivables"):
        suggested_query = "What is our unbilled revenue and total receivables?"
    if prompt_cols[3].button("🛡️ Data Quality Caveats"):
        suggested_query = "What are the data quality issues in our Monday.com boards?"

    # Chat Memory
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I am your Monday.com BI Agent. Ask me anything about your deals pipeline, project execution, or ask for a leadership briefing."}
        ]

    # Render Chat Messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # User Input Handling
    user_prompt = st.chat_input("Ask a business question (e.g. 'How is our pipeline looking for energy sector this quarter?')...")
    
    if suggested_query:
        user_prompt = suggested_query

    if user_prompt:
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing Monday.com boards..."):
                response_text = agent.answer_query(user_prompt)
                st.markdown(response_text)
                st.session_state.messages.append({"role": "assistant", "content": response_text})

# ----------------------------------------------------
# TAB 2: EXECUTIVE BI DASHBOARD
# ----------------------------------------------------
with tab_dash:
    st.subheader("Executive Visual Analytics")

    d_col1, d_col2 = st.columns(2)

    with d_col1:
        st.markdown("### Deals Pipeline Value by Sector")
        sector_df = pd.DataFrame(pipe_summary.get("sector_summary", []))
        if not sector_df.empty:
            sector_df['Sector/service'] = sector_df['Sector/service'].replace('', 'Unassigned')
            fig_sec = px.bar(
                sector_df.sort_values('total_val', ascending=False),
                x='Sector/service',
                y='total_val',
                title="Pipeline Value (INR) by Sector",
                labels={'total_val': 'Pipeline Value (INR)', 'Sector/service': 'Sector'},
                color='total_val',
                color_continuous_scale='Viridis'
            )
            st.plotly_chart(fig_sec, use_container_width=True)

    with d_col2:
        st.markdown("### Work Orders Completion Status")
        status_df = pd.DataFrame(
            list(ops_summary.get("status_breakdown", {}).items()),
            columns=['Status', 'Count']
        )
        if not status_df.empty:
            fig_stat = px.pie(
                status_df,
                names='Status',
                values='Count',
                title="Project Execution Status Distribution",
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            st.plotly_chart(fig_stat, use_container_width=True)

    st.markdown("---")

    f_col1, f_col2 = st.columns(2)
    with f_col1:
        st.markdown("### Financial Breakdown: Billed vs Unbilled Revenue")
        fin_data = pd.DataFrame([
            {"Category": "Billed Revenue", "Amount": ops_summary.get("total_billed_val_inr", 0)},
            {"Category": "Unbilled Revenue", "Amount": ops_summary.get("total_unbilled_val_inr", 0)},
            {"Category": "Outstanding Receivables", "Amount": ops_summary.get("total_receivable_val_inr", 0)}
        ])
        fig_fin = px.bar(
            fin_data,
            x='Category',
            y='Amount',
            color='Category',
            title="Revenue Realization (INR)",
            color_discrete_sequence=['#10B981', '#F59E0B', '#EF4444']
        )
        st.plotly_chart(fig_fin, use_container_width=True)

    with f_col2:
        st.markdown("### Cross-Board Linkage Insight")
        st.info(f"**Linked Work Orders**: {cross_summary.get('linked_to_deal_reference', 0)} / {cross_summary.get('total_work_orders', 0)} Work Orders mapped to active Deals via Deal References.")
        st.metric(
            label="Revenue Realization Rate",
            value=f"{cross_summary.get('billed_realization_rate_percent', 0)}%",
            delta="51% Billed vs Total Contract"
        )

# ----------------------------------------------------
# TAB 3: LEADERSHIP UPDATES
# ----------------------------------------------------
with tab_leadership:
    st.subheader("Leadership Meeting Briefing Generator")
    st.caption("Auto-generates a formatted briefing for founder updates, board meetings, or executive reviews.")

    if st.button("Generate Fresh Leadership Briefing"):
        st.cache_resource.clear()

    update_doc = engine.generate_leadership_update()
    st.markdown(update_doc)

    st.download_button(
        label="Download Leadership Briefing (.md)",
        data=update_doc,
        file_name="skylark_leadership_update.md",
        mime="text/markdown"
    )

# ----------------------------------------------------
# TAB 4: DATA RESILIENCE & INTEGRITY
# ----------------------------------------------------
with tab_data:
    st.subheader("Data Resilience & Data Quality Transparency")
    st.caption("Underlying Monday.com boards contain real-world messy data. This engine cleans and flags missing records.")

    q1, q2 = st.columns(2)
    with q1:
        st.metric("Deals Board Data Quality Score", f"{engine.deals_report.get('quality_score', 100)}%")
        st.write("**Deals Caveats:**")
        for c in engine.deals_report.get('caveats', []):
            st.warning(c)

    with q2:
        st.metric("Work Orders Board Data Quality Score", f"{engine.work_orders_report.get('quality_score', 100)}%")
        st.write("**Work Orders Caveats:**")
        for c in engine.work_orders_report.get('caveats', []):
            st.warning(c)

    st.markdown("---")
    st.subheader("Raw Cleaned Datasets (Monday.com Synced)")

    dataset_option = st.selectbox("Select Board Dataset to Inspect", ["Deals Board", "Work Orders Board"])

    if dataset_option == "Deals Board":
        st.dataframe(engine.deals_df, use_container_width=True)
    else:
        st.dataframe(engine.work_orders_df, use_container_width=True)
