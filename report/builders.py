
from pptx import Presentation
from pptx.util import Inches as I, Pt
from pptx.enum.text import PP_ALIGN
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pathlib import Path
from PIL import Image

def add_title(slide, txt):
    if slide.shapes.title:
        slide.shapes.title.text = txt
    else:
        tf = slide.shapes.add_textbox(I(0.6), I(0.4), I(9.0), I(1.0)).text_frame
        run = tf.paragraphs[0].add_run(); run.text = txt; run.font.bold=True; run.font.size=Pt(28)

def build_ppt(payload:dict, out_path:str, tpl_path:str|None):
    prs = Presentation(tpl_path) if (tpl_path and Path(tpl_path).exists()) else Presentation()

    # Cover
    s0 = prs.slides.add_slide(prs.slide_layouts[0])
    add_title(s0, "Operational Excellence Assessment — Summary")
    body = s0.shapes.placeholders[1].text_frame if len(s0.shapes.placeholders)>1 else s0.shapes.add_textbox(I(0.8),I(1.6),I(8.0),I(4.5)).text_frame
    body.clear()
    for line in [
        f"Client: {payload.get('client','Client')}",
        f"Champion product: {payload.get('champion','—')}",
        f"Cost reduction target (Y1): {payload.get('cr_targets',[0])[0]:,.0f} SAR",
        f"Quick ratio (current): {payload.get('quick_ratio','—')}",
        f"Profit margin (current): {payload.get('profit_margin','—')}"
    ]:
        p = body.add_paragraph(); p.text=line; p.level=0

    # Observations (PQCDSM)
    s1 = prs.slides.add_slide(prs.slide_layouts[1])
    add_title(s1, "Observations (PQCDSM)")
    tf = s1.shapes.placeholders[1].text_frame if len(s1.shapes.placeholders)>1 else s1.shapes.add_textbox(I(0.8),I(1.2),I(8.0),I(4.5)).text_frame
    tf.clear()
    for para in payload.get("observations", [])[:10]:
        p = tf.add_paragraph(); p.text = para; p.level=0

    # Impact Waterfalls (Savings / Frozen Cash / Sales Opp) — simple bar substitute
    s2 = prs.slides.add_slide(prs.slide_layouts[5])
    add_title(s2, "Impact Overview")
    chart_data = CategoryChartData()
    chart_data.categories = ["Savings (Y1)","Frozen Cash","Sales Opportunity"]
    vals = [payload.get('cr_targets',[0])[0], payload.get('frozen_cash',0), payload.get('sales_opp',0)]
    chart_data.add_series("Impact (SAR)", vals)
    x,y,cx,cy = I(1), I(1.6), I(8), I(4.5)
    s2.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, x,y,cx,cy, chart_data)

    # VSM diagram image if provided
    vsm_img = payload.get("vsm_img",None)
    if vsm_img and Path(vsm_img).exists():
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        add_title(slide, "Value Stream Map (auto-drawn)")
        slide.shapes.add_picture(vsm_img, I(1), I(1.6), width=I(8))

    # Charter with signatures
    s3 = prs.slides.add_slide(prs.slide_layouts[1])
    add_title(s3, "VSM Charter — Sign-off")
    tf = s3.shapes.placeholders[1].text_frame if len(s3.shapes.placeholders)>1 else s3.shapes.add_textbox(I(0.8),I(1.2),I(8.0),I(4.5)).text_frame
    tf.clear()
    for k in ["scope","objectives","team","timeline"]:
        p = tf.add_paragraph(); p.text = f"{k.capitalize()}: {payload.get('charter',{}).get(k,'—')}"; p.level=0
    p = tf.add_paragraph(); p.text = "Approvals:"; p.level=0
    for sign in payload.get("approvals", []):
        tf.add_paragraph().text = f" - {sign.get('role')}: {sign.get('name')} — {sign.get('status','Pending')}"

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    prs.save(out_path)
    return out_path
