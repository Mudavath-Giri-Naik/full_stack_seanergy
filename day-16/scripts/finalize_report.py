"""Builds Day_16_Final_Submission.docx at the owner's request even with missing screenshots: inserts the real images and turns each missing marker cell into an explicit 'not completed' statement."""
import subprocess,sys
from pathlib import Path
from docx import Document
root=Path(__file__).resolve().parents[1]
subprocess.check_call([sys.executable,str(root/'scripts'/'insert_screenshots.py')])
src=root/'Day_16_Incomplete.docx'
if not src.exists(): src=root/'Day_16_Final_Submission.docx'
doc=Document(src); left=[]
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            txt=cell.text.strip()
            if txt.startswith('[[SCREENSHOT_'):
                n=txt.split(']]')[0].split('_')[-1]; reason=(lambda x:x[:1].upper()+x[1:])(txt.split('Not captured yet:')[-1].strip()) if 'Not captured yet:' in txt else ''
                cell.text=''; r=cell.paragraphs[0].add_run(f'Screenshot {int(n)} not completed – no evidence available. {reason}'.strip()); r.italic=True; left.append(int(n))
out=root/'Day_16_Final_Submission.docx'; doc.save(out)
if src.name=='Day_16_Incomplete.docx': src.unlink()
print(out.name,'| disclosed as not completed:',left)
