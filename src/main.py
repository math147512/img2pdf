# ======= Aから順にラベル付けしてPDF化するプログラム =======
import os
import tempfile
from PIL import Image, ImageOps
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from datetime import date

# ===== 設定 =====
student_id = int(input("学籍番号を入力: "))
today = date.today().strftime("%Y%m%d")

IMAGE_DIR = "converting"
OUTPUT_PDF = f"output/{today}-{student_id}.pdf"
IMAGE_EXTENSIONS = (
    ".jpg", ".jpeg", ".png",
    ".bmp", ".gif", ".tif", ".tiff", ".webp"
)
os.makedirs(os.path.dirname(OUTPUT_PDF), exist_ok=True)

# ===== ラベル生成 =====

def get_label(n):
    result = ""
    while True:
        result = chr(ord('A') + n % 26) + result
        n = n // 26 - 1
        if n < 0:
            break
    return f"({result})"

# ===== 画像取得 =====

image_files = sorted(
    f for f in os.listdir(IMAGE_DIR)
    if f.lower().endswith(IMAGE_EXTENSIONS)
)

pdf = canvas.Canvas(OUTPUT_PDF, pagesize=A4)

page_w, page_h = A4

for i, filename in enumerate(image_files):

    label = get_label(i)

    image_path = os.path.join(IMAGE_DIR, filename)

    img = Image.open(image_path)

    # iPhoneの回転情報を反映
    img = ImageOps.exif_transpose(img)

    temp_path = os.path.join(tempfile.gettempdir(), f"page_{i}.jpg")
    img.convert("RGB").save(temp_path)

    img_w, img_h = img.size

    # ラベル
    pdf.setFont("Helvetica-Bold", 48)

    label_y = page_h - 60

    pdf.drawCentredString(
        page_w / 2,
        label_y,
        label
    )

    # 画像配置
    top_margin = 120
    side_margin = 40
    bottom_margin = 40

    available_w = page_w - 2 * side_margin
    available_h = page_h - top_margin - bottom_margin

    scale = min(
        available_w / img_w,
        available_h / img_h
    )

    draw_w = img_w * scale
    draw_h = img_h * scale

    x = (page_w - draw_w) / 2
    y = bottom_margin + (available_h - draw_h) / 2

    pdf.drawImage(
        temp_path,
        x,
        y,
        width=draw_w,
        height=draw_h
    )

    pdf.showPage()

pdf.save()

print("完成:", OUTPUT_PDF)