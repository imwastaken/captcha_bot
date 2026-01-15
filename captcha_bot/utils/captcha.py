from PIL import Image, ImageDraw, ImageFont
import random
import io


def generate_captcha() -> tuple[bytes, str]:
    width, height = 250, 100
    img = Image.new('RGB', (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    chars = 'ABCEFGHJKLMNPQRSTUVWXYZ23456789'
    captcha_text = ''.join(random.choices(chars, k=5))

    try:
        font_main = ImageFont.truetype("Divagon.otf", 45)
        font_bg = ImageFont.truetype("Divagon.otf", 22)
    except:
        font_main = ImageFont.load_default()
        font_bg = font_main

    for _ in range(80):
        x = random.randint(0, width)
        y = random.randint(0, height)
        r = random.randint(1, 2)
        gray = random.randint(180, 220)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(gray, gray, gray))

    for _ in range(8):
        start = (random.randint(0, width), random.randint(0, height))
        end = (random.randint(0, width), random.randint(0, height))
        gray = random.randint(170, 210)
        draw.line([start, end], fill=(gray, gray, gray), width=1)

    for _ in range(15):
        char = random.choice(chars)
        x = random.randint(0, width - 25)
        y = random.randint(0, height - 25)
        gray = random.randint(180, 215)
        draw.text((x, y), char, font=font_bg, fill=(gray, gray, gray))

    x_offset = 15
    for char in captcha_text:
        color = (random.randint(30, 80), random.randint(80, 130), random.randint(100, 150))
        y_offset = random.randint(10, 20)
        draw.text((x_offset, y_offset), char, font=font_main, fill=color)
        x_offset += 45

    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)

    return buffer.getvalue(), captcha_text