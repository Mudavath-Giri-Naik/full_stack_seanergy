import struct
import sys
from pathlib import Path
from docx import Document
from docx.shared import Inches

MAX_W, MAX_H = 6.05, 7.4  # inches; keeps each picture inside its bordered cell and on one page

root = Path(__file__).resolve().parents[1]
# Optional first argument: source .docx containing the [[SCREENSHOT_XX]] markers (default: the original template).
source = Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'Day_11_Hands_On.docx'
doc = Document(source)


def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    if head[:8] != b'\x89PNG\r\n\x1a\n':
        raise SystemExit(f'{path} is not a PNG file')
    return struct.unpack('>II', head[16:24])


for n in range(1, 11):
    marker = f'[[SCREENSHOT_{n:02d}]]'
    img = root / 'screenshots' / f'screenshot-{n:02d}.png'
    if not img.is_file():
        raise SystemExit(f'Missing {img}')
    w_px, h_px = png_size(img)
    width = min(MAX_W, MAX_H * w_px / h_px)  # preserve aspect ratio, limit height as well as width
    found = 0
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if p.text.strip() == marker:
                        p.clear()
                        p.add_run().add_picture(str(img), width=Inches(width))
                        found += 1
    if found != 1:
        raise SystemExit(f'{marker}: expected one location, got {found}')
doc.save(root / 'Day_11_Final_Submission.docx')
print('Inserted all 10 screenshots. Review final document and update observed results before submission.')
