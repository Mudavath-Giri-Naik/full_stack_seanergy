"""Assemble the 11 final PNGs from real captures in scratch_caps/ (browser captures + rendered evidence reports).
Only adds labelled caption bands / side-by-side layout; no pixel of captured content is altered."""
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
caps = root / 'scratch_caps'
out = root / 'screenshots'
out.mkdir(exist_ok=True)


def font(size, bold=False):
    for name in ('segoeuib.ttf' if bold else 'segoeui.ttf', 'arial.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def band(width, lines, bg=(238, 242, 247)):
    f = font(16)
    h = 12 + 24 * len(lines)
    im = Image.new('RGB', (width, h), bg)
    d = ImageDraw.Draw(im)
    for i, line in enumerate(lines):
        d.text((14, 8 + 24 * i), line, font=font(16, i == 0), fill=(20, 30, 50))
    return im


def stack(*ims, pad=0):
    w = max(i.width for i in ims)
    canvas = Image.new('RGB', (w, sum(i.height for i in ims) + pad * (len(ims) - 1)), 'white')
    y = 0
    for i in ims:
        canvas.paste(i, (0, y))
        y += i.height + pad
    return canvas


def side(a, b, gap=16):
    h = max(a.height, b.height)
    canvas = Image.new('RGB', (a.width + b.width + gap, h), (200, 205, 215))
    canvas.paste(a, (0, 0))
    canvas.paste(b, (a.width + gap, 0))
    return canvas


for n, name in [(1, 's01'), (3, 's03'), (4, 's04'), (7, 's07'), (8, 's08'), (9, 's09'), (10, 's10'), (11, 's11')]:
    Image.open(caps / f'{name}.png').convert('RGB').save(out / f'screenshot-{n:02d}.png')

# 02: jwt.io decoder with disposable expired token (top part of page only, no secret entered)
exp = 1796144628
iat = 1796142828
fmt = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
j = Image.open(caps / 'jwtio-decoded.png').convert('RGB').crop((0, 0, 1400, 935))
cap = band(1400, [
    'Screenshot 2 - jwt.io decoder (https://jwt.io, real browser capture 2026-12-02) with a DISPOSABLE, already-expired demo token',
    f'Token generated locally with a throwaway key that is NOT the project secret; claims are non-sensitive. No real login token or signing key was pasted.',
    f'iat={iat} -> {fmt(iat)}    exp={exp} -> {fmt(exp)}  (30 min lifetime; already expired when decoded)',
    '"Invalid Signature" is expected: I did not paste any key; the secret box shows the default placeholder text of jwt.io.',
])
stack(cap, j).save(out / 'screenshot-02.png')

# 05: employee list
e = Image.open(caps / 'emp-list.png').convert('RGB')
stack(band(e.width, ['Screenshot 5 - Browser (Chromium via Playwright, localhost:5174): signed in as the employee account (Anita Rao | employee)',
                     'Ticket list shows only her own ticket (#1); Ravi Kumar\'s ticket #2 is not returned by GET /tickets for this role.']), e).save(out / 'screenshot-05.png')

# 06: agent list + detail after status change
l = Image.open(caps / 'agent-list.png').convert('RGB')
d = Image.open(caps / 'agent-detail.png').convert('RGB')
pair = side(l, d)
stack(band(pair.width, ['Screenshot 6 - Browser (Chromium via Playwright, localhost:5174): signed in as the support agent (Support Agent | agent)',
                        'LEFT: agent list shows both employees\' tickets (2 matching). RIGHT: agent opened #2 (Ravi Kumar), changed status and saved: "Status updated." The comment author field shows the signed-in agent.']), pair).save(out / 'screenshot-06.png')
for i in range(1, 12):
    im = Image.open(out / f'screenshot-{i:02d}.png')
    print(i, im.size)
