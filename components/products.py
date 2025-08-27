
import pandas as pd

PS_COLS = ["Product Name","Cost per Unit (SAR)","Profit per Unit","Total Margin / Unit","Total Cost / Unit",
           "Total Quantity (BOX)","Sales (SAR)","Gross-Margin / Unit  (SAR)","Gross Margin 2020 %",
           "Start Quantity in Inventory Jan 2019","End Quantity in Inventory Dec 2019","Days to Inventory Turnover",
           "Manufacturing Time (Hour)","# of Touching Points - Total"]

def score_products(df: pd.DataFrame, weights: dict) -> pd.DataFrame:
    def norm(s, positive=True):
        s = pd.to_numeric(s, errors="coerce")
        if s.dropna().empty: return s.fillna(0)
        mn, mx = s.min(), s.max()
        out = s.apply(lambda x: 1.0 if (mx-mn)==0 and not pd.isna(x) else ((x-mn)/(mx-mn) if (mx-mn)!=0 else 0))
        if not positive: out = 1 - out
        return out.fillna(0.0)
    score = (
        norm(df["Sales (SAR)"], True) * weights.get("w_rev",20) +
        norm(df["Cost per Unit (SAR)"], True) * weights.get("w_cost",15) +
        norm(df["Gross-Margin / Unit  (SAR)"], True) * weights.get("w_margin_u",15) +
        norm(df["Total Quantity (BOX)"], True) * weights.get("w_qty",10) +
        norm(df["Days to Inventory Turnover"], True) * weights.get("w_inv_days",10) +
        norm(df["Manufacturing Time (Hour)"], True) * weights.get("w_ct",10) +
        norm(df["# of Touching Points - Total"], True) * weights.get("w_touch",10)
    )
    out = df.copy()
    out["Impact Score"] = score
    out = out.sort_values("Impact Score", ascending=False)
    return out
