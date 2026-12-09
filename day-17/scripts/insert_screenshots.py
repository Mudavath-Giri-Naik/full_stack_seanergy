from pathlib import Path
from docx import Document
from docx.shared import Inches
from PIL import Image
root=Path(__file__).resolve().parents[1]
doc=Document(root/'Day_17_Hands_On.docx')
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            if cell.text.startswith('SCREENSHOT_'):
                num=int(cell.text.split('_')[1].split()[0]);path=root/'screenshots'/f'screenshot_{num:02d}.png'
                if not path.exists():print('Missing',path.name);continue
                with Image.open(path) as im:w,h=im.size
                width=min(6.1,5.0*w/h)
                cell.text='';cell.paragraphs[0].add_run().add_picture(str(path),width=Inches(width))
doc.save(root/'Day_17_Final_Submission.docx')
print('Saved final document copy; update results from actual evidence.')
