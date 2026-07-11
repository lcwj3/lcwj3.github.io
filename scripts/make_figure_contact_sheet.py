from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
files = sorted((root / "img_cs" / "paper_figures").glob("*-representative.png"))
thumb_w, thumb_h = 320, 240
sheet = Image.new("RGB", (thumb_w * 4, (thumb_h + 34) * ((len(files) + 3) // 4)), "white")
draw = ImageDraw.Draw(sheet)
for index, file in enumerate(files):
    image = Image.open(file).convert("RGB")
    image.thumbnail((thumb_w - 12, thumb_h - 12))
    x = (index % 4) * thumb_w + (thumb_w - image.width) // 2
    y = (index // 4) * (thumb_h + 34) + (thumb_h - image.height) // 2
    sheet.paste(image, (x, y))
    draw.text(((index % 4) * thumb_w + 6, (index // 4) * (thumb_h + 34) + thumb_h + 3), file.name[:45], fill="#111827")
sheet.save(root / ".paper-cache" / "figure-contact-sheet.jpg", quality=88)
