from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

def load_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def render_card(filename: str, w: int, h: int, title_size: int):
    img = Image.new("RGB", (w, h), (11, 18, 32))
    d = ImageDraw.Draw(img)
    # Subtle gradient band + emerald accent bar
    for i in range(w):
        t = i / max(1, w)
        d.line([(i, 0), (i, h)], fill=(int(11 + 8 * t), int(18 + 18 * t), int(32 + 24 * t)))
    d.rectangle([0, 0, 14, h], fill=(5, 150, 105))
    # Decorative subtle grid on right
    for x in range(int(w * 0.65), w, 44):
        d.line([(x, 0), (x, h)], fill=(25, 42, 68), width=1)
    for y in range(0, h, 44):
        d.line([(int(w * 0.65), y), (w, y)], fill=(25, 42, 68), width=1)
    # TL Badge
    d.rounded_rectangle([68, int(h * 0.17), 146, int(h * 0.17) + 74], radius=16, fill=(5, 150, 105))
    d.text((84, int(h * 0.17) + 14), "TL", font=load_font(40, True), fill=(11, 18, 32))
    d.text((168, int(h * 0.17) + 12), "ENTERPRISE FINTECH PLATFORM", font=load_font(18, True), fill=(52, 211, 153))
    d.text((168, int(h * 0.17) + 38), "INCOME TAX ACT 1961 & 2025 (TY 2026-27)", font=load_font(15, False), fill=(148, 163, 184))

    d.text((68, int(h * 0.36)), "TaxLedger", font=load_font(title_size, True), fill=(255, 255, 255))
    d.text((68, int(h * 0.56)), "Enterprise Tax Intelligence & ITR Management", font=load_font(28, False), fill=(226, 232, 240))
    d.text((68, int(h * 0.67)), "Income Tax  •  Financial Analytics  •  Document Intelligence  •  CA Workspace", font=load_font(20, False), fill=(52, 211, 153))

    # Footer pills
    pills = ["Next.js 15 + TS", "FastAPI + Decimal", "98% Engine Coverage", "26 Modules"]
    px = 68
    py = int(h * 0.80)
    f_pill = load_font(16, True)
    for txt in pills:
        bw = int(d.textlength(txt, font=f_pill)) + 32
        d.rounded_rectangle([px, py, px + bw, py + 38], radius=19, fill=(20, 30, 51), outline=(52, 211, 153), width=1)
        d.text((px + 16, py + 9), txt, font=f_pill, fill=(241, 245, 249))
        px += bw + 14

    out = ASSETS / filename
    img.save(out, format="PNG")
    print(f"Saved {out} ({w}x{h})")

render_card("linkedin-thumbnail.png", 1200, 627, 84)
render_card("github-banner.png", 1280, 420, 70)