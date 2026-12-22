import json, os, urllib.request, textwrap
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime, timezone

OWNER="callmetechnophile"
REPO="callmetechnophile"
W,H=920,300
BG=(5,17,10); PANEL=(7,24,13); BORDER=(20,57,34)
GREEN=(63,225,105); TEXT=(226,241,231); MUTED=(137,166,146); DIM=(47,94,61)

def font(size,bold=False):
    paths=[
      "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
      "/usr/share/fonts/truetype/liberation2/LiberationMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf"
    ]
    for p in paths:
        if os.path.exists(p): return ImageFont.truetype(p,size)
    return ImageFont.load_default()

F_HEAD=font(18,True); F_CMD=font(13); F_SHA=font(12); F_MSG=font(13,True); F_TIME=font(11)

token=os.environ.get("GITHUB_TOKEN","")
url=f"https://api.github.com/repos/{OWNER}/{REPO}/commits?per_page=4"
req=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"profile-readme-generator","Authorization":f"Bearer {token}" if token else ""})
with urllib.request.urlopen(req,timeout=30) as response:
    commits=json.load(response)
if not commits: raise RuntimeError("GitHub returned no commits; refusing to generate a fabricated timeline.")

def age(iso):
    dt=datetime.fromisoformat(iso.replace("Z","+00:00"))
    days=max(0,(datetime.now(timezone.utc)-dt).days)
    if days==0:return "now"
    if days==1:return "1 day ago"
    if days<30:return f"{days} days ago"
    if days<365:return f"{days//30} months ago"
    return f"{days//365} years ago"

items=[]
for c in reversed(commits):
    msg=c["commit"]["message"].splitlines()[0].strip()
    if len(msg)>70: msg=msg[:67]+"..."
    items.append({
      "sha":c["sha"][:7],
      "message":msg,
      "age":age(c["commit"]["committer"]["date"]),
      "branch":"main" if c is commits[0] else ""
    })

def render(revealed, final=False):
    im=Image.new("RGB",(W,H),BG)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((10,10,W-10,H-10),radius=16,fill=PANEL,outline=BORDER,width=2)
    d.text((34,26),"▦  About",font=F_HEAD,fill=TEXT)
    d.text((145,29),"git log --graph",font=F_CMD,fill=MUTED)
    d.line((30,58,W-30,58),fill=BORDER,width=1)
    d.rounded_rectangle((30,72,W-30,H-28),radius=10,fill=(6,20,11),outline=(16,43,25),width=1)
    d.text((48,88),"$ git log --graph --oneline --decorate",font=F_CMD,fill=MUTED)
    y0=139; gap=39
    # graph spine appears only once the first entry has been revealed
    if revealed:
        d.line((61,y0+4,61,y0+gap*(len(items)-1)+4),fill=(25,112,53),width=3)
    for idx,item in enumerate(items):
        if idx>=revealed: continue
        y=y0+idx*gap
        d.rounded_rectangle((55,y-5,67,y+7),radius=2,fill=GREEN if idx==len(items)-1 else (32,157,72))
        d.text((82,y-6),item["sha"],font=F_SHA,fill=GREEN)
        d.text((154,y-7),item["message"],font=F_MSG,fill=TEXT)
        d.text((W-48,y-5),item["age"],font=F_TIME,fill=MUTED,anchor="ra")
        if item["branch"]:
            label="(HEAD -> main)"
            d.text((154+min(360,d.textlength(item["message"],font=F_MSG)),y-6),label,font=F_TIME,fill=GREEN)
    if final:
        d.rounded_rectangle((W-205,H-55,W-48,H-35),radius=8,fill=(12,48,25),outline=(31,110,54))
        d.text((W-126,H-45),"LATEST COMMIT",font=F_TIME,fill=GREEN,anchor="mm")
    return im

frames=[]
# Empty opening, then oldest-to-newest commit entries are progressively revealed.
empty=render(0)
for _ in range(10): frames.append(empty)
for n in range(1,len(items)+1):
    frame=render(n,final=(n==len(items)))
    for _ in range(8): frames.append(frame)
final=render(len(items),True)
for _ in range(18): frames.append(final)
frames[0].save("assets/commit-timeline-reveal.gif",save_all=True,append_images=frames[1:],duration=120,loop=0,optimize=True,disposal=2)
print(f"Generated animated timeline with {len(items)} real commits; latest {items[-1]['sha']}: {items[-1]['message']}")
