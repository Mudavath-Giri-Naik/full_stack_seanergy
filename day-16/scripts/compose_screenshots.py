"""Builds screenshots/NN.png from real captures in screenshots/raw (crops and vertical stacks only; originals are kept)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parents[1]; raw=root/'screenshots'/'raw'; out=root/'screenshots'
def trim_terminal(im):
    """Remove empty black rows below the last line of terminal output."""
    g=im.convert('L'); w,h=g.size; px=g.load(); last=40
    for y in range(40,h):
        if any(px[x,y]>90 for x in range(0,w,2)): last=y
    return im.crop((0,0,w,min(h,last+14)))
def label(im,text):
    band=34; c=Image.new('RGB',(im.width,im.height+band),'white'); c.paste(im,(0,band))
    d=ImageDraw.Draw(c)
    try: f=ImageFont.truetype('arialbd.ttf',18)
    except OSError: f=ImageFont.load_default()
    d.text((8,7),text,fill='black',font=f); return c
def stack(parts,gap=10):
    w=max(p.width for p in parts); h=sum(p.height for p in parts)+gap*(len(parts)-1)
    c=Image.new('RGB',(w,h),'white'); y=0
    for p in parts: c.paste(p,(0,y)); y+=p.height+gap
    return c
o=lambda n: Image.open(raw/n).convert('RGB')
for n in ['01','02','03','04','12']: trim_terminal(o(f'{n}.png')).save(out/f'{n}.png')
stack([trim_terminal(o('10a.png')),trim_terminal(o('10b.png'))]).save(out/'10.png')
stack([trim_terminal(o('09a.png')),label(o('09b_html_report.png').crop((140,0,1140,680)),'Playwright HTML report (evidence/playwright-report-day16) from the final run')]).save(out/'09.png')
ticket=(130,255,1150,630)
stack([label(o('07a_created.png').crop(ticket),'1. Created (Open)'),label(o('07b_in_progress.png').crop(ticket),'2. Updated to In progress'),label(o('07c_closed.png').crop(ticket),'3. Closed (SLA badge shows Completed)')]).save(out/'07.png')
stack([label(o('08a_employee_list.png').crop((100,0,1180,700)),'Employee Anita: only her own tickets, no AI chat tab'),label(o('08c_employee_detail.png').crop((130,255,1150,560)),'Employee ticket detail: no Change status control'),label(o('08b_triage_fallback.png').crop((150,890,1130,1350)),'Agent triage, provider disabled (0 tokens): human-reviewed values saved, no reply sent')]).save(out/'08.png')
for p in sorted(out.glob('[0-9][0-9].png')):
    with Image.open(p) as im: print(p.name,im.size)

