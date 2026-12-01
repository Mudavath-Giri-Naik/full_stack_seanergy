from pathlib import Path
from docx import Document
from docx.shared import Inches
root=Path(__file__).resolve().parents[1]
doc=Document(root/'Day_11_Hands_On.docx')
for n in range(1,11):
    marker=f'[[SCREENSHOT_{n:02d}]]'
    img=root/'screenshots'/f'screenshot-{n:02d}.png'
    if not img.is_file(): raise SystemExit(f'Missing {img}')
    found=0
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if p.text.strip()==marker:
                        p.clear(); p.add_run().add_picture(str(img),width=Inches(6.05)); found+=1
    if found!=1: raise SystemExit(f'{marker}: expected one location, got {found}')
doc.save(root/'Day_11_Final_Submission.docx')
print('Inserted all 10 screenshots. Review final document and update observed results before submission.')
