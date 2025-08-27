
import streamlit as st, pandas as pd, numpy as np, yaml
from pathlib import Path
from io import BytesIO
from components.state import sidebar_ws, ensure_dirs
from components.financials import FIN_COLS, compute_financials
from components.products import PS_COLS, score_products
from components.vsm_draw import draw_vsm
from components.observations import compose_pqcdsm
from components.ai_helpers import draft_observation_stub, use_ai
from report.builders import build_ppt

st.set_page_config(page_title="Kafaa — OE Assessment (v30)", layout="wide")
st.title("Kafaa — OE Assessment (Clean v30)")
st.caption("Financials → Product selection → VSM + Wastes → Observations → Export with sign-off.")

sidebar_ws()
ensure_dirs()

# Brand & Industry
with st.sidebar:
    st.header("Brand & Industry")
    brand_mode = st.selectbox("Brand Mode", ["Kafaa","Co-brand","White-label"], key="brand_mode")
    prof_choice = st.selectbox("Industry profile", ["default","defense_unmanned"], key="industry_profile")
    st.file_uploader("Client logo (PNG/JPG)", type=["png","jpg","jpeg"], key="client_logo_up")

# Load profile
profile = yaml.safe_load(Path("profiles/industry_profiles.yaml").read_text(encoding="utf-8"))
prof = profile.get(prof_choice, profile["default"])
if "inherits" in prof:
    base = profile[prof["inherits"]]
    p = base.copy(); p.update(prof); prof = p

tabs = st.tabs(["01 Financial Assessment","02 Product Selection","03 VSM Builder & Wastes","04 Observations","05 Export"])

# --- Financials ---
with tabs[0]:
    st.subheader("02 — Financial Assessment")
    st.write("Paste or type rows below (headers are fixed). Add up to 3 years.")
    if "fin_df" not in st.session_state:
        st.session_state["fin_df"] = pd.DataFrame(columns=FIN_COLS)
    fin_df = st.data_editor(st.session_state["fin_df"], num_rows="dynamic", use_container_width=True, key="fin_edit")

    if len(fin_df)>0:
        fin_calc = compute_financials(fin_df)
        st.dataframe(fin_calc, use_container_width=True)
        st.session_state["cr_targets"] = list(fin_calc["Cost Reduction Target"].fillna(0).values)
        st.session_state["profit_margin"] = float(fin_calc["Profit Margin"].iloc[-1] or np.nan)
        st.session_state["quick_ratio"] = float(fin_calc["Quick Ratio"].iloc[-1] or np.nan)
        st.success(f"Y1 Cost-Reduction Target: {st.session_state['cr_targets'][0] if st.session_state['cr_targets'] else 0:,.0f} SAR")

# --- Product Selection ---
with tabs[1]:
    st.subheader("03 — Product Selection")
    if "ps_df" not in st.session_state:
        st.session_state["ps_df"] = pd.DataFrame(columns=PS_COLS)
    with st.expander("Weights (drag to tune)"):
        w_rev = st.slider("Sales/Revenue",0,40,20); w_cost=st.slider("Cost/Unit",0,30,15)
        w_margin_u=st.slider("Margin/Unit",0,30,15); w_qty=st.slider("Volume",0,20,10)
        w_inv_days=st.slider("Inventory Days",0,20,10); w_ct=st.slider("Manufacturing Time",0,20,10)
        w_touch=st.slider("Touch Points",0,20,10)
    weights = dict(w_rev=w_rev,w_cost=w_cost,w_margin_u=w_margin_u,w_qty=w_qty,w_inv_days=w_inv_days,w_ct=w_ct,w_touch=w_touch)
    ps_df = st.data_editor(st.session_state["ps_df"], num_rows="dynamic", use_container_width=True, key="ps_edit")
    if len(ps_df)>0:
        scored = score_products(ps_df, weights)
        st.dataframe(scored, use_container_width=True)
        champion = scored["Product Name"].iloc[0]
        st.success(f"Champion product: **{champion}**")
        st.session_state["champion"] = champion

# --- VSM Builder & Wastes ---
with tabs[2]:
    st.subheader("04 — VSM Builder & Wastes")
    lanes = prof.get("lanes", ["Supplier","Inbound","Stores","Production","QA","Outbound","Customer"])
    st.caption("Add steps, choose lanes and positions; the map renders below.")
    if "vsm_steps" not in st.session_state:
        st.session_state["vsm_steps"] = []
    with st.form("vsm_add"):
        c1,c2,c3,c4,c5 = st.columns([2,2,2,2,2])
        with c1:
            label = st.text_input("Step label", "")
        with c2:
            lane = st.selectbox("Lane", list(range(len(lanes))), format_func=lambda i: lanes[i])
        with c3:
            x = st.slider("Position (0..1)", 0.0, 1.0, 0.1)
        with c4:
            ct = st.number_input("CT (sec)", 0.0, 99999.0, 60.0, step=1.0)
        with c5:
            wip = st.number_input("WIP (units)", 0, 100000, 0, step=1)
        submitted = st.form_submit_button("Add step")
        if submitted and label:
            st.session_state["vsm_steps"].append({"id":len(st.session_state["vsm_steps"])+1,"label":label,"lane_index":int(lane),"x":float(x),"ct":ct,"wip":wip})
    st.write(pd.DataFrame(st.session_state["vsm_steps"]))

    st.markdown("**Flow**")
    if "vsm_arrows" not in st.session_state: st.session_state["vsm_arrows"]=[]
    c1,c2,c3,c4 = st.columns(4)
    with c1: a1 = st.number_input("From step #",1,999,1)
    with c2: a1l = st.selectbox("From lane", list(range(len(lanes))), format_func=lambda i: lanes[i])
    with c3: a2 = st.number_input("To step #",1,999,1)
    with c4: a2l = st.selectbox("To lane", list(range(len(lanes))), format_func=lambda i: lanes[i], key="lane2")
    if st.button("Add arrow"):
        s1 = next((s for s in st.session_state["vsm_steps"] if s["id"]==a1), None)
        s2 = next((s for s in st.session_state["vsm_steps"] if s["id"]==a2), None)
        if s1 and s2:
            st.session_state["vsm_arrows"].append({"x1":s1["x"],"lane1":int(a1l),"x2":s2["x"],"lane2":int(a2l)})
    st.write(pd.DataFrame(st.session_state["vsm_arrows"]))

    st.markdown("**Push / Pull markers**")
    if "vsm_pp" not in st.session_state: st.session_state["vsm_pp"]=[]
    pp_lane = st.selectbox("Lane", list(range(len(lanes))), format_func=lambda i: lanes[i], key="pp_lane")
    pp_x = st.slider("Position",0.0,1.0,0.2,key="pp_x")
    pp_t = st.selectbox("Type", ["pull","push"], key="pp_t")
    if st.button("Add marker"):
        st.session_state["vsm_pp"].append({"lane":int(pp_lane),"x":float(pp_x),"type":pp_t})
    st.write(pd.DataFrame(st.session_state["vsm_pp"]))

    bottleneck = st.selectbox("Bottleneck step id", [s["id"] for s in st.session_state["vsm_steps"]] if st.session_state["vsm_steps"] else [None])

    # Draw
    if st.button("Render VSM"):
        img = draw_vsm(lanes, st.session_state["vsm_steps"], st.session_state["vsm_arrows"], st.session_state["vsm_pp"], bottleneck_id=bottleneck)
        st.image(img, caption="Auto-drawn VSM")
        st.session_state["vsm_img"] = img

    # Wastes questionnaire (simple)
    st.markdown("---")
    st.markdown("**Waste self-check (auto-scores against benchmarks)**")
    wastes = prof.get("wastes", [])
    results = {}
    for w in wastes:
        with st.expander(w["name"].title(), expanded=False):
            score = 0
            for q in w["questions"]:
                if q["type"]=="number":
                    val = st.number_input(q["q"], value=0.0, step=1.0, key=f"q_{w['name']}_{q['q']}")
                    thr = q.get("threshold",0)
                    score += 1 if val>thr else 0
                elif q["type"]=="bool":
                    val = st.checkbox(q["q"], key=f"q_{w['name']}_{q['q']}")
                    score += 1 if val else 0
            results[w["name"]] = score
    st.session_state["waste_scores"] = results

# --- Observations ---
with tabs[3]:
    st.subheader("05 — Observations (PQCDSM)")
    # Collect a few numeric cues
    fpy = st.number_input("First-pass yield (%)", 0.0, 100.0, 99.0)
    takt = st.number_input("Takt (sec)", 1.0, 100000.0, 60.0)
    ct_bn = st.number_input("Bottleneck CT (sec)", 1.0, 100000.0, 75.0)
    wip_before_bn = st.number_input("WIP before bottleneck (units)", 0, 100000, 10)
    rework_cost = st.number_input("Avg rework cost per batch (SAR)", 0.0, 1e9, 1000.0, step=100.0)
    otd = st.number_input("On-time delivery (%)", 0.0, 100.0, 92.0)
    skills_x = st.number_input("Cross-training at bottleneck (%)", 0.0, 100.0, 60.0)

    draft = compose_pqcdsm({
        "fpy": fpy, "takt": takt, "ct_bottleneck": ct_bn, "wip_units": wip_before_bn,
        "rework_cost": rework_cost, "otd": otd, "skills_xtrain": skills_x,
        "cr_target": (st.session_state.get("cr_targets",[0])[0] if st.session_state.get("cr_targets") else 0)
    })
    st.markdown("___")
    st.markdown("**Drafted observations**")
    for p in draft:
        st.markdown(p)

    # Optional AI (use env var OPENAI_API_KEY to enable; here we provide a strong rule-based stub)
    if st.button("Generate narrative (rule-based)"):
        text = draft_observation_stub({"fpy":fpy,"wip_before_bn":wip_before_bn,"rework_cost_sar":rework_cost,"site":st.session_state.get("client_name","the plant")})
        st.session_state["narrative"] = text
    st.text_area("Narrative (editable)", value=st.session_state.get("narrative",""), height=180, key="narrative_box")

# --- Export ---
with tabs[4]:
    st.subheader("06 — Export & Sign-off")
    client = st.text_input("Client name (for export)", value=st.session_state.get("client_name","Client"))
    approvals = st.data_editor(pd.DataFrame([{"role":"Sponsor","name":"","email":"","status":"Pending"},
                                             {"role":"Ops Lead","name":"","email":"","status":"Pending"}]), num_rows="dynamic", use_container_width=True, key="approvals_tbl")
    payload = {
        "client": client,
        "champion": st.session_state.get("champion","—"),
        "cr_targets": st.session_state.get("cr_targets",[0,0,0]),
        "quick_ratio": st.session_state.get("quick_ratio","—"),
        "profit_margin": f"{(st.session_state.get('profit_margin',np.nan))*100:.1f}%",
        "frozen_cash": 0, "sales_opp": 0,
        "vsm_img": st.session_state.get("vsm_img", None),
        "observations": st.session_state.get("narrative", "").split("\n") if st.session_state.get("narrative") else [],
        "charter": {
            "scope": st.session_state.get("scope",""),
            "objectives": st.session_state.get("objectives",""),
            "team": st.session_state.get("team",""),
            "timeline": st.session_state.get("timeline","")
        },
        "approvals": approvals.to_dict(orient="records")
    }
    st.code(str(payload)[:800])
    tpl = "assets/Kafaa_Template.pptx" if Path("assets/Kafaa_Template.pptx").exists() else None
    if st.button("Build PPTX"):
        outp = f"exports/Assessment_{client.replace(' ','_')}.pptx"
        build_ppt(payload, outp, tpl)
        st.success(f"Created {outp}")
        with open(outp, "rb") as f: st.download_button("Download PPTX", f, file_name=Path(outp).name)

    st.caption("Email approvals: configure SMTP via environment variables in Streamlit Cloud if required.")
