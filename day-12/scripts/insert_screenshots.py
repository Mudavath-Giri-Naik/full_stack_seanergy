from pathlib import Path
from docx import Document
from docx.shared import Inches
from PIL import Image
root=Path(__file__).resolve().parents[1]
# Claude may first save a revised text draft without changing markers.
source=root/'Day_12_Hands_On.docx'
draft=root/'Day_12_Updated_Text.docx'
doc=Document(draft if draft.exists() else source)
for n in range(1,12):
    marker=f'[[SCREENSHOT_{n:02d}]]'; img=root/'screenshots'/f'screenshot-{n:02d}.png'
    if not img.is_file(): raise SystemExit(f'Missing actual evidence: {img}')
    with Image.open(img) as im: w,h=im.size
    width=min(6.0,4.6*w/h)
    found=0
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if p.text.strip()==marker:
                        p.clear();p.add_run().add_picture(str(img),width=Inches(width));found+=1
    if found!=1: raise SystemExit(f'{marker}: expected one location, got {found}')
doc.save(root/'Day_12_Final_Submission.docx')
print('Inserted 11 screenshots. Review final document, observed results and remaining requirements.')
