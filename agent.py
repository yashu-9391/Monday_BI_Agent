import os
import re
from bi_engine import MondayBIEngine

class FounderBIAgent:
    def __init__(self):
        self.engine = MondayBIEngine()
        self.is_loaded = False

    def ensure_loaded(self):
        if not self.is_loaded:
            self.engine.load_data()
            self.is_loaded = True

    def answer_query(self, user_query):
        """
        Interprets natural language queries from founders/executives and 
        returns structured insights, data metrics, and caveats.
        """
        self.ensure_loaded()
        query_lower = user_query.lower()

        # 1. Leadership Update Request
        if any(w in query_lower for w in ['leadership', 'update', 'executive', 'briefing', 'summary for founders', 'report']):
            return self.engine.generate_leadership_update()

        # 2. Pipeline / Sales Questions
        if any(w in query_lower for w in ['pipeline', 'sales', 'deals', 'funnel', 'win rate']):
            return self._handle_pipeline_query(query_lower)

        # 3. Operations / Work Order Questions
        if any(w in query_lower for w in ['work order', 'operation', 'project', 'completion', 'execution', 'delay']):
            return self._handle_operations_query(query_lower)

        # 4. Financials / Receivables / Unbilled Revenue
        if any(w in query_lower for w in ['billed', 'unbilled', 'revenue', 'receivable', 'financial', 'money', 'cash']):
            return self._handle_financials_query(query_lower)

        # 5. Data Quality / Caveats
        if any(w in query_lower for w in ['quality', 'caveat', 'missing', 'null', 'resilience', 'clean']):
            return self._handle_quality_query()

        # Sector specific query check
        sectors = ['mining', 'renewables', 'powerline', 'energy', 'aviation', 'construction', 'dsp']
        for sec in sectors:
            if sec in query_lower:
                return self._handle_sector_query(sec)

        # General Fallback Response with key highlights
        return self._handle_general_query(user_query)

    def _handle_pipeline_query(self, query_lower):
        pipe = self.engine.get_pipeline_summary()
        caveats = self.engine.deals_report.get('caveats', [])

        res = f"### Sales Pipeline & Funnel Breakdown\n\n"
        res += f"- **Total Deals in Pipeline**: {pipe.get('total_deals', 0)}\n"
        res += f"- **Total Pipeline Value**: Rs. {pipe.get('total_pipeline_value_inr', 0):,.2f}\n"
        res += f"- **Open Deals**: {pipe.get('open_deals', 0)}\n"
        res += f"- **Won Deals**: {pipe.get('won_deals', 0)}\n"
        res += f"- **Win Rate**: {pipe.get('win_rate_percent', 0)}%\n\n"

        res += "**Pipeline Value by Sector:**\n"
        for sec in pipe.get('sector_summary', []):
            name = sec.get('Sector/service') if sec.get('Sector/service') else 'Unassigned'
            res += f"- **{name}**: Rs. {sec.get('total_val', 0):,.2f} ({sec.get('deal_count', 0)} deals)\n"

        if caveats:
            res += "\n*Data Quality Caveat*: " + "; ".join(caveats)
        return res

    def _handle_operations_query(self, query_lower):
        ops = self.engine.get_operations_summary()
        res = f"### Project Execution & Operations Summary\n\n"
        res += f"- **Total Work Orders**: {ops.get('total_orders', 0)}\n"
        res += f"- **Project Completion Rate**: {ops.get('completion_rate_percent', 0)}%\n"
        res += f"- **Total Executed Contract Value**: Rs. {ops.get('total_contract_val_inr', 0):,.2f}\n\n"

        res += "**Work Orders Status Breakdown:**\n"
        for st, cnt in ops.get('status_breakdown', {}).items():
            res += f"- **{st}**: {cnt} projects\n"

        return res

    def _handle_financials_query(self, query_lower):
        ops = self.engine.get_operations_summary()
        cross = self.engine.get_cross_board_insights()

        res = f"### Financials, Billing & Receivables Overview\n\n"
        res += f"- **Total Contract Value**: Rs. {ops.get('total_contract_val_inr', 0):,.2f}\n"
        res += f"- **Billed Revenue**: Rs. {ops.get('total_billed_val_inr', 0):,.2f} ({cross.get('billed_realization_rate_percent', 0)}% realization)\n"
        res += f"- **Unbilled Revenue (Pipeline to Bill)**: Rs. {ops.get('total_unbilled_val_inr', 0):,.2f}\n"
        res += f"- **Outstanding Receivables**: Rs. {ops.get('total_receivable_val_inr', 0):,.2f}\n"
        return res

    def _handle_sector_query(self, sector_name):
        pipe = self.engine.get_pipeline_summary()
        ops = self.engine.get_operations_summary()

        pipe_sec = [s for s in pipe.get('sector_summary', []) if sector_name in str(s.get('Sector/service', '')).lower()]
        ops_sec = [s for s in ops.get('sector_summary', []) if sector_name in str(s.get('Sector', '')).lower()]

        res = f"### Sector Analysis: {sector_name.title()}\n\n"
        
        if pipe_sec:
            s_data = pipe_sec[0]
            res += f"**Sales Pipeline ({sector_name.title()}):**\n"
            res += f"- Total Deals: {s_data.get('deal_count', 0)}\n"
            res += f"- Total Pipeline Value: Rs. {s_data.get('total_val', 0):,.2f}\n\n"
        else:
            res += f"No active pipeline deals specifically tagged under {sector_name.title()}.\n\n"

        if ops_sec:
            o_data = ops_sec[0]
            res += f"**Operations & Work Orders ({sector_name.title()}):**\n"
            res += f"- Active Work Orders: {o_data.get('order_count', 0)}\n"
            res += f"- Total Contract Value: Rs. {o_data.get('total_contract', 0):,.2f}\n"
            res += f"- Total Billed Amount: Rs. {o_data.get('total_billed', 0):,.2f}\n"
        else:
            res += f"No active work orders tagged under {sector_name.title()}.\n"

        return res

    def _handle_quality_query(self):
        d_caveats = self.engine.deals_report.get('caveats', [])
        w_caveats = self.engine.work_orders_report.get('caveats', [])

        res = f"### Data Resilience & Quality Report\n\n"
        res += f"**Deals Board Quality Score**: {self.engine.deals_report.get('quality_score', 100)}%\n"
        for c in d_caveats:
            res += f"- [Caveat] {c}\n"

        res += f"\n**Work Orders Board Quality Score**: {self.engine.work_orders_report.get('quality_score', 100)}%\n"
        for c in w_caveats:
            res += f"- [Caveat] {c}\n"

        return res

    def _handle_general_query(self, user_query):
        res = f"Here is a summary based on your query: *\"{user_query}\"*\n\n"
        res += self.engine.generate_leadership_update()
        return res
