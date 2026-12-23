from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from urllib.request import urlopen
from io import BytesIO
import random, math, os

W,H=875,311
BG=(5,17,10); PANEL=(7,24,13); GRID=(12,39,22); GREEN=(63,255,112); SOFT=(150,255,177)
FONT_PATH="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT=ImageFont.truetype(FONT_PATH,70)
SMALL=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",14)
SUB=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",17)
NAME_FONT=ImageFont.truetype(FONT_PATH,68)
NAME_TEXT="Ayushman"
NAME_TRACKING=4
NAME_X=312
NAME_Y=84

def base():
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.rounded_rectangle((8,8,W-8,H-8),radius=18,fill=PANEL,outline=(18,58,33),width=2)
    # subtle pixel matrix
    for y in range(20,H-20,10):
        for x in range(20,W-20,10):
            d.rectangle((x,y,x+5,y+5),fill=GRID)
    d.text((310,40),"~/callmetechnophile $ whoami",font=SMALL,fill=(154,187,161))
    d.text((310,198),"Electronics  •  AI  •  Computational Systems",font=SUB,fill=(224,255,232))
    d.text((310,239),"Bengaluru, India   ·   @callmetechnophile",font=SMALL,fill=SOFT)
    # Use the actual GitHub profile avatar. Never redraw or recolor its identity mark.
    avatar_url="https://avatars.githubusercontent.com/u/166318522?v=4"
    avatar=Image.open(BytesIO(urlopen(avatar_url,timeout=20).read())).convert("RGBA")
    avatar=ImageOps.fit(avatar,(210,210),method=Image.Resampling.LANCZOS,centering=(.5,.5))
    mask=Image.new("L",(210,210),0)
    ImageDraw.Draw(mask).ellipse((0,0,209,209),fill=255)
    im.paste(avatar,(69,50),mask)
    d=ImageDraw.Draw(im)
    d.ellipse((68,49,280,261),outline=(25,25,34),width=2)
    return im

# Render the final word into a mask, then reveal its lit matrix cells from noise.
mask=Image.new("L",(540,105),0); md=ImageDraw.Draw(mask)
# Build a tracked word mask so the name uses the full hero column without clipping.
name_x=4
for character in NAME_TEXT:
    md.text((name_x,0),character,font=NAME_FONT,fill=255,stroke_width=0)
    name_x += md.textlength(character,font=NAME_FONT) + NAME_TRACKING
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
            d.rectangle((NAME_X+x,NAME_Y+y,NAME_X+x+4,NAME_Y+y+4),fill=(20,90,43))
    for xx,yy in cells:
        if (xx,yy) in shown:
            c=GREEN if frame>27 else (35,190+random.randrange(0,60),75+random.randrange(0,40))
            d.rectangle((NAME_X+xx,NAME_Y+yy,NAME_X+xx+5,NAME_Y+yy+5),fill=c)
        elif frame<28 and random.random()<.055:
            d.rectangle((NAME_X+xx,NAME_Y+yy,NAME_X+xx+5,NAME_Y+yy+5),fill=(24,92,43))
    # final clean, readable title
    if frame>=29:
        name_x=NAME_X
        for character in NAME_TEXT:
            d.text((name_x,NAME_Y),character,font=NAME_FONT,fill=GREEN)
            name_x += d.textlength(character,font=NAME_FONT) + NAME_TRACKING
    # subtle glow pass
    glow=im.filter(ImageFilter.GaussianBlur(9))
    im=Image.blend(im,glow,.12)
    frames.append(im.convert("P",palette=Image.Palette.ADAPTIVE,colors=128))
# hold the resolved name for readability
for _ in range(12): frames.append(frames[-1].copy())
os.makedirs("assets",exist_ok=True)
frames[0].save("assets/ayushman-pixel-reveal.gif",save_all=True,append_images=frames[1:],duration=75,loop=0,optimize=True,disposal=2)
