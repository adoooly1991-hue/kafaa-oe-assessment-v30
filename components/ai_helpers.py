
import os

def use_ai():
    return os.getenv("OPENAI_API_KEY") is not None

def draft_observation_stub(context:dict)->str:
    # Rule-based structured paragraph if no API key
    name = context.get("client","Client")
    plant = context.get("site","the plant")
    lines = []
    lines.append(f"Material Flow was traced during Gemba at {plant}. A sequential flow exists, yet excessive handling persists across stages.")
    if context.get("wip_before_bn",0)>0:
        lines.append(f"WIP before the bottleneck averaged {context['wip_before_bn']} units, indicating waiting and unbalanced flow.")
    if context.get("fpy",100)<98:
        lines.append(f"First-pass yield measured {context['fpy']:.1f}%, driving rework and scrap.")
    if context.get("rework_cost_sar",0)>0:
        lines.append(f"Estimated rework cost per batch is {context['rework_cost_sar']:,.0f} SAR, consuming labor and machine capacity.")
    lines.append("These conditions elevate lead time, tie up cash, and mask true capacity. Address via pull systems, WIP limits, defect containment, and SMED at changeovers.")
    return " ".join(lines)

