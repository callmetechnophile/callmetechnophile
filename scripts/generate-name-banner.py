from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from urllib.request import urlopen
from io import BytesIO
import random
import os

W, H = 875, 311
BG = (5, 17, 10)
PANEL = (7, 24, 13)
GRID = (12, 39, 22)
GREEN = (63, 255, 112)
SOFT = (150, 255, 177)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
NAME_FONT = ImageFont.truetype(f"{FONT_DIR}/DejaVuSansMono-Bold.ttf", 47)
SMALL = ImageFont.truetype(f"{FONT_DIR}/DejaVuSansMono.ttf", 14)
SUB = ImageFont.truetype(f"{FONT_DIR}/DejaVuSansMono-Bold.ttf", 15)

NAME_TEXT = "Ayushman Patro"
NAME_TRACKING = 1
NAME_X = 300
NAME_Y = 99
CELL = 6


def tracked_positions(draw, text, font, tracking):
    positions = []
    x = 0
    for character in text:
        positions.append((character, x))
        x += draw.textlength(character, font=font) + tracking
    return positions


def base():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(
        (8, 8, W - 8, H - 8), radius=18,
        fill=PANEL, outline=(18, 58, 33), width=2
    )

    # Phosphor matrix texture: square LED cells with restrained scanlines.
    for y in range(20, H - 20, 10):
        for x in range(20, W - 20, 10):
            d.rounded_rectangle((x, y, x + 5, y + 5), radius=1, fill=GRID)
    for y in range(24, H - 20, 4):
        d.line((20, y, W - 20, y), fill=(7, 27, 16), width=1)

    d.text((300, 40), "~/callmetechnophile $ whoami",
           font=SMALL, fill=(154, 187, 161))
    d.text((300, 198),
           "ELECTRONICS  /  AI  /  COMPUTATIONAL ENGINEERING",
           font=SUB, fill=(224, 255, 232))
    d.text((300, 239), "BENGALURU, INDIA   //   @CALLMETECHNOPHILE",
           font=SMALL, fill=SOFT)

    # Preserve the exact GitHub avatar artwork and its original colours.
    avatar_url = "https://avatars.githubusercontent.com/u/166318522?v=4"
    avatar = Image.open(
        BytesIO(urlopen(avatar_url, timeout=20).read())
    ).convert("RGBA")
    avatar = ImageOps.fit(
        avatar, (210, 210), method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.5)
    )
    mask = Image.new("L", (210, 210), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 209, 209), fill=255)
    im.paste(avatar, (69, 50), mask)

    d = ImageDraw.Draw(im)
    d.ellipse((68, 49, 280, 261), outline=(25, 25, 34), width=2)
    return im


# Build a tracked full-name mask for the pixel-to-clean-type transition.
mask = Image.new("L", (550, 80), 0)
md = ImageDraw.Draw(mask)
positions = tracked_positions(md, NAME_TEXT, NAME_FONT, NAME_TRACKING)
for character, x in positions:
    md.text((x, 0), character, font=NAME_FONT, fill=255)

cells = []
for yy in range(0, 80, CELL):
    for xx in range(0, 550, CELL):
        if mask.getpixel((min(xx + CELL // 2, 549),
                          min(yy + CELL // 2, 79))) > 80:
            cells.append((xx, yy))

random.seed(41)
order = cells[:]
random.shuffle(order)

frames = []
REVEAL_FRAMES = 30
TOTAL_FRAMES = 38

for frame in range(TOTAL_FRAMES):
    im = base()
    d = ImageDraw.Draw(im)

    progress = min(1.0, frame / (REVEAL_FRAMES - 1))
    shown_count = int(len(order) * progress)
    shown = set(order[:shown_count])

    # Faint signal noise appears only during the transition.
    if frame < REVEAL_FRAMES:
        for _ in range(110):
            x = random.randrange(0, 550, CELL)
            y = random.randrange(0, 80, CELL)
            if random.random() < 0.32:
                d.rectangle(
                    (NAME_X + x, NAME_Y + y,
                     NAME_X + x + 3, NAME_Y + y + 3),
                    fill=(20, 90, 43)
                )

    for xx, yy in cells:
        if (xx, yy) in shown and frame < REVEAL_FRAMES - 1:
            shade = (35, random.randrange(190, 250),
                     random.randrange(75, 115))
            d.rectangle(
                (NAME_X + xx, NAME_Y + yy,
                 NAME_X + xx + 4, NAME_Y + yy + 4),
                fill=shade
            )

    # Final frames use clean, anti-aliased typography with no pixel overlay.
    if frame >= REVEAL_FRAMES - 1:
        d = ImageDraw.Draw(im)
        for character, x in positions:
            d.text(
                (NAME_X + x, NAME_Y), character,
                font=NAME_FONT, fill=GREEN
            )

    # Glow is limited to transition frames. The final title remains crisp.
    if frame < REVEAL_FRAMES - 1:
        glow = im.filter(ImageFilter.GaussianBlur(5))
        im = Image.blend(im, glow, 0.08)

    frames.append(
        im.convert("P", palette=Image.Palette.ADAPTIVE, colors=256)
    )

# Hold the fully resolved name, then stop. No infinite loop back to noisy text.
for _ in range(14):
    frames.append(frames[-1].copy())

os.makedirs("assets", exist_ok=True)
frames[0].save(
    "assets/ayushman-pixel-reveal.gif",
    save_all=True,
    append_images=frames[1:],
    duration=75,
    optimize=True,
    disposal=2
)
