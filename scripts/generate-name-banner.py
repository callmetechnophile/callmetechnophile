from PIL import Image, ImageDraw, ImageFont, ImageFilter
from urllib.request import urlopen
from io import BytesIO
import random, math, os

W,H=875,311
BG=(5,17,10); PANEL=(7,24,13); GRID=(12,39,22); GREEN=(63,255,112); SOFT=(150,255,177)
FONT_PATH="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT=ImageFont.truetype(FONT_PATH,70)
SMALL=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",14)
SUB=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",22)

def base():
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.rounded_rectangle((8,8,W-8,H-8),radius=18,fill=PANEL,outline=(18,58,33),width=2)
    # subtle pixel matrix
    for y in range(20,H-20,10):
        for x in range(20,W-20,10):
            d.rectangle((x,y,x+5,y+5),fill=GRID)
    d.text((310,40),"~/callmetechnophile $ whoami",font=SMALL,fill=(154,187,161))
    d.text((310,198),"Electronics / AI / Computational Engineering",font=SUB,fill=(224,255,232))
    d.text((310,239),"Bengaluru, India   ·   @callmetechnophile",font=SMALL,fill=SOFT)
    # avatar panel with circular pixelated identity mark
    cx,cy=174,155
    d.ellipse((53,34,295,276),fill=(10,44,23),outline=(43,166,80),width=3)
    # draw initials as crisp block glyphs
    d.rounded_rectangle((103,92,244,117),radius=12,fill=(0,8,3))
    d.rounded_rectangle((119,124,145,222),radius=12,fill=(0,8,3))
    d.rounded_rectangle((155,124,181,222),radius=12,fill=(0,8,3))
    d.rounded_rectangle((191,124,217,222),radius=12,fill=(0,8,3))
    d.rounded_rectangle((103,195,244,221),radius=12,fill=(0,8,3))
    return im

# Render the final word into a mask, then reveal its lit matrix cells from noise.
mask=Image.new("L",(540,105),0); md=ImageDraw.Draw(mask)
md.text((4,0),"Ayushman",font=FONT,fill=255,stroke_width=0)
# use grid cells; keep pixel edges crisp
cells=[]
for yy in range(0,105,7):
    for xx in range(0,540,7):
        if mask.getpixel((min(xx+3,539),min(yy+3,104)))>80: cells.append((xx,yy))
random.seed(41); order=cells[:]; random.shuffle(order)
frames=[]
total=max(1,len(order))
for frame in range(34):
    im=base()
    d=ImageDraw.Draw(im)
    # low-level scattered signal noise in the name field
    progress=min(1,max(0,(frame-3)/25))
    shown=set(order[:int(len(order)*progress)])
    # transition starts as a disordered cloud and resolves into glyph pixels
    for j in range(170):
        x=random.randrange(0,540,7); y=random.randrange(0,105,7)
        if frame<27 and random.random()>.45:
            d.rectangle((310+x,79+y,314+x,83+y),fill=(20,90,43))
    for xx,yy in cells:
        if (xx,yy) in shown:
            c=GREEN if frame>27 else (35,190+random.randrange(0,60),75+random.randrange(0,40))
            d.rectangle((312+xx,80+yy,317+xx,85+yy),fill=c)
        elif frame<28 and random.random()<.055:
            d.rectangle((312+xx,80+yy,317+xx,85+yy),fill=(24,92,43))
    # final clean, readable title
    if frame>=29:
        d.text((312,80),"Ayushman",font=FONT,fill=GREEN)
    # subtle glow pass
    glow=im.filter(ImageFilter.GaussianBlur(9))
    im=Image.blend(im,glow,.12)
    frames.append(im.convert("P",palette=Image.Palette.ADAPTIVE,colors=128))
# hold the resolved name for readability
for _ in range(12): frames.append(frames[-1].copy())
os.makedirs("assets",exist_ok=True)
frames[0].save("assets/ayushman-pixel-reveal.gif",save_all=True,append_images=frames[1:],duration=75,loop=0,optimize=True,disposal=2)
