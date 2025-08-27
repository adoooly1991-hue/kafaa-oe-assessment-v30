
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

def draw_vsm(lanes, steps, arrows, pushpull, bottleneck_id=None, out_path='exports/images/vsm.png'):
    W, H = 1600, 900
    lane_h = int(H/(len(lanes)+1))
    im = Image.new('RGB',(W,H),(255,255,255))
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype('DejaVuSans.ttf', 18)
        fb = ImageFont.truetype('DejaVuSans-Bold.ttf', 20)
    except:
        f = fb = None
    # lanes
    for i, lane in enumerate(lanes):
        y = (i+1)*lane_h
        d.line([(50,y),(W-50,y)], fill=(200,200,200), width=2)
        d.text((10,y-20), lane, fill=(60,60,60), font=fb)
    # steps: each step has {id, lane_index, x (0..1), label, ct, wip}
    for s in steps:
        x = int(100 + s.get('x',0.1)*(W-200))
        y = int((s.get('lane_index',0)+1)*lane_h)
        box = [(x-80,y-40),(x+80,y+40)]
        color = (230,240,255) if s.get('id')!=bottleneck_id else (255,235,235)
        d.rectangle(box, fill=color, outline=(60,60,60), width=2)
        d.text((x-70,y-30), s.get('label','Step'), fill=(0,0,0), font=fb)
        d.text((x-70,y-5), f"CT: {s.get('ct','—')}s", fill=(0,0,0), font=f)
        d.text((x-70,y+18), f"WIP: {s.get('wip','—')}", fill=(0,0,0), font=f)
    # arrows
    for a in arrows:
        x1 = int(100 + a['x1']*(W-200)); y1 = int((a['lane1']+1)*lane_h)
        x2 = int(100 + a['x2']*(W-200)); y2 = int((a['lane2']+1)*lane_h)
        d.line([(x1,y1),(x2,y2)], fill=(0,0,0), width=3)
        # arrow head
        d.polygon([(x2,y2),(x2-8,y2-6),(x2-8,y2+6)], fill=(0,0,0))
    # push/pull icons
    for p in pushpull:
        x = int(100 + p['x']*(W-200)); y = int((p['lane']+1)*lane_h)
        if p['type']=='pull':
            d.ellipse([(x-10,y-10),(x+10,y+10)], fill=(0,180,0))
        else:
            d.rectangle([(x-10,y-10),(x+10,y+10)], fill=(200,0,0))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path)
    return out_path
