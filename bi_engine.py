import pandas as pd
import numpy as np
from monday_api import get_board_data
from data_cleaner import process_monday_board, clean_deals_data, clean_work_orders_data

DEALS_BOARD_ID = 5030968393
WORK_ORDERS_BOARD_ID = 5030968016

class MondayBIEngine:
    def __init__(self):
        self.deals_df = pd.DataFrame()
        self.work_orders_df = pd.DataFrame()
        self.deals_report = {}
        self.work_orders_report = {}

    def load_data(self):
        """Fetch and clean data from both Monday.com boards."""
        # 1. Fetch Deals Board
        deals_raw = get_board_data(DEALS_BOARD_ID)
        deals_df_raw, _ = process_monday_board(deals_raw)
        self.deals_df, self.deals_report = clean_deals_data(deals_df_raw)

        # 2. Fetch Work Orders Board
        wo_raw = get_board_data(WORK_ORDERS_BOARD_ID)
        wo_df_raw, _ = process_monday_board(wo_raw)
        self.work_orders_df, self.work_orders_report = clean_work_orders_data(wo_df_raw)

        return {
            "deals_count": len(self.deals_df),
            "wo_count": len(self.work_orders_df),
            "deals_quality": self.deals_report,
            "wo_quality": self.work_orders_report
        }

    # ----------------------------------------------------
    # 1. SALES PIPELINE ANALYTICS
    # ----------------------------------------------------
    def get_pipeline_summary(self):
        df = self.deals_df
        if df.empty:
            return {}

        status_col = 'Deal Status' if 'Deal Status' in df.columns else 'Status'
        val_col = 'Masked Deal value'

        total_deals = len(df)
        total_pipeline_val = df[val_col].sum() if val_col in df.columns else 0

        # Status breakdown
        status_counts = df[status_col].value_counts().to_dict() if status_col in df.columns else {}
        won_deals = status_counts.get('Won', 0) + status_counts.get('Closed Won', 0)
        open_deals = status_counts.get('Open', 0)
        lost_deals = status_counts.get('Lost', 0) + status_counts.get('Closed Lost', 0)

        win_rate = (won_deals / (won_deals + lost_deals) * 100) if (won_deals + lost_deals) > 0 else 0.0

        # Sector breakdown
        sector_col = 'Sector/service'
        sector_summary = {}
        if sector_col in df.columns and val_col in df.columns:
            sector_agg = df.groupby(sector_col).agg(
                deal_count=('Name', 'count'),
                total_val=(val_col, 'sum'),
                avg_val=(val_col, 'mean')
            ).reset_index()
            sector_summary = sector_agg.to_dict(orient='records')

        # Quarterly breakdown
        quarter_col = 'Close Quarter'
        quarter_summary = {}
        if quarter_col in df.columns and val_col in df.columns:
            q_agg = df.groupby(quarter_col).agg(
                deal_count=('Name', 'count'),
                total_val=(val_col, 'sum')
            ).reset_index().sort_values('Close Quarter')
            quarter_summary = q_agg.to_dict(orient='records')

        return {
            "total_deals": total_deals,
            "total_pipeline_value_inr": round(total_pipeline_val, 2),
            "open_deals": open_deals,
            "won_deals": won_deals,
            "lost_deals": lost_deals,
            "win_rate_percent": round(win_rate, 1),
            "status_breakdown": status_counts,
            "sector_summary": sector_summary,
            "quarter_summary": quarter_summary
        }

    # ----------------------------------------------------
    # 2. WORK ORDERS / OPERATIONAL ANALYTICS
    # ----------------------------------------------------
    def get_operations_summary(self):
        df = self.work_orders_df
        if df.empty:
            return {}

        status_col = 'Status'
        contract_col = 'Amount in Rupees (Excl of GST) (Masked)'
        billed_col = 'Billed Value in Rupees (Excl of GST.) (Masked)'
        unbilled_col = 'Amount to be billed in Rs. (Exl. of GST) (Masked)'
        receivable_col = 'Amount Receivable (Masked)'

        total_orders = len(df)
        status_counts = df[status_col].value_counts().to_dict() if status_col in df.columns else {}

        completed = status_counts.get('Completed', 0)
        completion_rate = (completed / total_orders * 100) if total_orders > 0 else 0.0

        total_contract_val = df[contract_col].sum() if contract_col in df.columns else 0.0
        total_billed_val = df[billed_col].sum() if billed_col in df.columns else 0.0
        total_unbilled_val = df[unbilled_col].sum() if unbilled_col in df.columns else 0.0
        total_receivable_val = df[receivable_col].sum() if receivable_col in df.columns else 0.0

        # Sector breakdown
        sector_summary = []
        if 'Sector' in df.columns and contract_col in df.columns:
            s_agg = df.groupby('Sector').agg(
                order_count=('Name', 'count'),
                total_contract=(contract_col, 'sum'),
                total_billed=(billed_col, 'sum') if billed_col in df.columns else (contract_col, 'count')
            ).reset_index()
            sector_summary = s_agg.to_dict(orient='records')

        return {
            "total_orders": total_orders,
            "completion_rate_percent": round(completion_rate, 1),
            "status_breakdown": status_counts,
            "total_contract_val_inr": round(total_contract_val, 2),
            "total_billed_val_inr": round(total_billed_val, 2),
            "total_unbilled_val_inr": round(total_unbilled_val, 2),
            "total_receivable_val_inr": round(total_receivable_val, 2),
            "sector_summary": sector_summary
        }

    # ----------------------------------------------------
    # 3. CROSS-BOARD LINKAGE ANALYTICS
    # ----------------------------------------------------
    def get_cross_board_insights(self):
        if self.deals_df.empty or self.work_orders_df.empty:
            return {}

        # Match Work Orders (Serial #) with Deals (Item ID or name or Client Code)
        wo_df = self.work_orders_df
        deals_df = self.deals_df

        serial_col = 'Serial #'
        client_code_col = 'Customer Name Code'

        linked_orders = wo_df[wo_df[serial_col].notna()] if serial_col in wo_df.columns else pd.DataFrame()
        linkage_count = len(linked_orders)

        # Revenue realization: Billed amount vs expected contract value
        contract_col = 'Amount in Rupees (Excl of GST) (Masked)'
        billed_col = 'Billed Value in Rupees (Excl of GST.) (Masked)'

        billed_realization_rate = 0.0
        if contract_col in wo_df.columns and billed_col in wo_df.columns:
            total_contract = wo_df[contract_col].sum()
            total_billed = wo_df[billed_col].sum()
            if total_contract > 0:
                billed_realization_rate = (total_billed / total_contract) * 100

        return {
            "total_work_orders": len(wo_df),
            "linked_to_deal_reference": linkage_count,
            "linkage_rate_percent": round((linkage_count / len(wo_df) * 100), 1) if len(wo_df) > 0 else 0.0,
            "billed_realization_rate_percent": round(billed_realization_rate, 1)
        }

    # ----------------------------------------------------
    # 4. LEADERSHIP UPDATE GENERATOR
    # ----------------------------------------------------
    def generate_leadership_update(self, sector_filter=None):
        pipe = self.get_pipeline_summary()
        ops = self.get_operations_summary()
        cross = self.get_cross_board_insights()

        deals_caveats = self.deals_report.get('caveats', [])
        wo_caveats = self.work_orders_report.get('caveats', [])

        update_text = f"""
# EXECUTIVE LEADERSHIP UPDATE
**Generated from Live Monday.com Data**

---

### 1. Sales Pipeline & Revenue Funnel
- **Total Pipeline Deals**: {pipe.get('total_deals', 0)}
- **Total Pipeline Value**: Rs. {pipe.get('total_pipeline_value_inr', 0):,.2f}
- **Win Rate**: {pipe.get('win_rate_percent', 0)}% ({pipe.get('won_deals', 0)} Won / {pipe.get('open_deals', 0)} Open / {pipe.get('lost_deals', 0)} Lost)

**Top Sectors by Pipeline Value:**
"""
        for sec in pipe.get('sector_summary', [])[:5]:
            update_text += f"- **{sec.get('Sector/service', 'Other')}**: Rs. {sec.get('total_val', 0):,.2f} ({sec.get('deal_count', 0)} deals)\n"

        update_text += f"""
---

### 2. Operations & Project Execution
- **Total Active Work Orders**: {ops.get('total_orders', 0)}
- **Project Completion Rate**: {ops.get('completion_rate_percent', 0)}%
- **Total Executed Contract Value**: Rs. {ops.get('total_contract_val_inr', 0):,.2f}
- **Billed Revenue**: Rs. {ops.get('total_billed_val_inr', 0):,.2f} ({cross.get('billed_realization_rate_percent', 0)}% Billed Realization)
- **Unbilled Revenue (Pending Billing)**: Rs. {ops.get('total_unbilled_val_inr', 0):,.2f}
- **Outstanding Receivables**: Rs. {ops.get('total_receivable_val_inr', 0):,.2f}

---

### 3. Data Resilience & Quality Caveats
*Transparency disclosures on underlying dataset completeness:*
"""
        all_caveats = deals_caveats + wo_caveats
        if all_caveats:
            for c in all_caveats:
                update_text += f"- [Caveat] {c}\n"
        else:
            update_text += "- [OK] No critical data quality issues flagged.\n"

        return update_text

