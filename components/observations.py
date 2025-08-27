
import math
def compose_pqcdsm(data):
    # data: dict with keys like fpy, ct_bottleneck, inventory_days, wip_units, safety_flags, delivery_otd, cost_targets, morale notes
    out = {"P":[],"Q":[],"C":[],"D":[],"S":[],"M":[]}
    # Production
    if data.get("ct_bottleneck") and data.get("takt"):
        gap = data["ct_bottleneck"] - data["takt"]
        if gap>0:
            out["P"].append(f"Bottleneck CT exceeds takt by {gap:.1f}s causing queues and missed throughput.")
    if data.get("wip_units",0)>0:
        out["P"].append(f"Average WIP of {data['wip_units']} units accumulates before critical steps, elongating lead time.")
    # Quality
    if data.get("fpy") and data["fpy"]<98:
        out["Q"].append(f"FPY measured {data['fpy']:.1f}% — below best practice (≥98%). Rework and scrap consume capacity.")
    # Cost
    if data.get("rework_cost"):
        out["C"].append(f"Rework cost per batch is estimated at {data['rework_cost']:,.0f} SAR; annualized impact depends on defect frequency.")
    if data.get("cr_target"):
        out["C"].append(f"Cost-reduction target for Year 1 calculated at {data['cr_target']:,.0f} SAR to meet profit goals.")
    # Delivery
    if data.get("otd") and data["otd"]<95:
        out["D"].append(f"On-time delivery at {data['otd']:.1f}% indicates schedule volatility.")
    # Safety
    if data.get("safety_flags"):
        out["S"].append("Safety risks observed during material handling and changeovers; standard work and 5S required.")
    # Morale
    if data.get("skills_xtrain") and data["skills_xtrain"]<70:
        out["M"].append(f"Cross-training at {data['skills_xtrain']:.0f}%; skill constraints amplify variability and overtime.")
    # Return structured paragraphs
    paras = []
    for k in ["P","Q","C","D","S","M"]:
        if out[k]:
            head = {"P":"Production","Q":"Quality","C":"Cost","D":"Delivery","S":"Safety","M":"Morale"}[k]
            paras.append(f"**{head}.** " + " ".join(out[k]))
    return paras
