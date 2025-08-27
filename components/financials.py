
import pandas as pd, numpy as np

FIN_COLS = ["Year","Revenue","COGS","Depreciation","G&A","Financial Expenses","Inventory","Current Assets","Current Liabilities",
            "Sales Target","Budgeted COGS","Budgeted G&A","Budgeted Depreciation","Budgeted Financial Expenses","Targeted Profit",
            "Targeted Profit Margin %","Cash (optional)"]

def compute_financials(df: pd.DataFrame) -> pd.DataFrame:
    df2 = df.copy()
    def _row(r):
        revenue = float(r.get("Revenue",0) or 0)
        cogs = float(r.get("COGS",0) or 0)
        dep = float(r.get("Depreciation",0) or 0)
        ga = float(r.get("G&A",0) or 0)
        finexp = float(r.get("Financial Expenses",0) or 0)
        ca = float(r.get("Current Assets",0) or 0)
        cl = float(r.get("Current Liabilities",0) or 0.000001)
        inv = float(r.get("Inventory",0) or 0)
        sales_target = float(r.get("Sales Target", revenue) or revenue)
        bud_cogs = float(r.get("Budgeted COGS", cogs) or cogs)
        bud_ga = float(r.get("Budgeted G&A", ga) or ga)
        bud_dep = float(r.get("Budgeted Depreciation", dep) or dep)
        bud_fin = float(r.get("Budgeted Financial Expenses", finexp) or finexp)
        tgt_profit_abs = r.get("Targeted Profit", None)
        tgt_margin_pct = r.get("Targeted Profit Margin %", None)
        try:
            tgt_margin = float(tgt_margin_pct)/100.0 if tgt_margin_pct not in (None,"") else None
        except Exception:
            tgt_margin = None
        if tgt_profit_abs in (None,"") and tgt_margin is not None:
            target_profit = sales_target * tgt_margin
        else:
            target_profit = float(tgt_profit_abs or 0)
        profit = revenue - cogs - dep - ga - finexp
        pm = (profit / revenue) if revenue else np.nan
        qr = (ca - inv)/cl if cl else np.nan
        cash = r.get("Cash (optional)", None)
        cr = (float(cash)/cl) if (cash not in (None,"") and cl) else np.nan
        planned = bud_cogs + bud_ga + bud_dep + bud_fin
        allowed = sales_target - target_profit
        cr_target = max(0.0, planned - allowed)
        return pd.Series({"Profit":profit,"Profit Margin":pm,"Quick Ratio":qr,"Cash Ratio":cr,
                          "Planned Total Cost":planned,"Allowed Total Cost":allowed,
                          "Cost Reduction Target":cr_target})
    metrics = df2.apply(_row, axis=1)
    return pd.concat([df2, metrics], axis=1)
