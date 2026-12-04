from pathlib import Path
from docx import Document
from docx.shared import Inches
from PIL import Image
root=Path(__file__).resolve().parents[1]
doc=Document(root/'Day_14_Hands_On.docx')
missing=[]
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            text=cell.text.strip()
            if not text.startswith('[[SCREENSHOT_'): continue
            n=int(text.split(']]')[0].split('_')[-1]); path=root/'screenshots'/f'{n:02}.png'
            if not path.exists(): missing.append(n); continue
            with Image.open(path) as im: w,h=im.size
            width=min(6.2,5.5*w/h)
            cell.text=''; p=cell.paragraphs[0]; p.alignment=1
            p.add_run().add_picture(str(path),width=Inches(width))
output=root/('Day_14_Final_Submission.docx' if not missing else 'Day_14_Incomplete.docx')
doc.save(output); print(output.name,'Missing:',missing)
