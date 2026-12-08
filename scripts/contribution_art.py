import os, json, urllib.request
from pathlib import Path
from datetime import date

query = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query":query,"variables":{"login":os.environ["PROFILE_USER"]}}).encode(), headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"profile-artwork"})
with urllib.request.urlopen(req, timeout=30) as response:
    result=json.load(response)
if result.get("errors"):
    raise RuntimeError(result["errors"])
calendar=result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks=calendar["weeks"]
palette=["#20263c","#4338ca","#7c3aed","#a78bfa","#22d3ee"]
maximum=max(1,max(d["contributionCount"] for w in weeks for d in w["contributionDays"]))
def color(n):
    return palette[0 if not n else min(4,1+int(3*n/maximum))]
def start(h,title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}" role="img"><title>{title}</title><rect width="1000" height="{h}" rx="16" fill="#080b16"/>']
def label(x,y,s,size=16,fill="#a5b4fc"):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-family="monospace" font-size="{size}">{s}</text>'
def save(name,parts):
    Path("assets").mkdir(exist_ok=True)
    Path("assets",name).write_text("".join(parts)+"</svg>",encoding="utf-8")
a=start(200,"Animated contribution arcade")
a.append(label(28,30,"CONTRIBUTION ARCADE",20,"#67e8f9"))
a.append(label(28,53,f'{calendar["totalContributions"]} contributions · rolling year',14))
for x,w in enumerate(weeks):
    for d in w["contributionDays"]:
        y=(date.fromisoformat(d["date"]).weekday()+1)%7
        a.append(f'<rect x="{28+x*17}" y="{68+y*16}" width="13" height="13" rx="3" fill="{color(d["contributionCount"])}"><title>{d["date"]}: {d["contributionCount"]}</title></rect>')
end=28+(len(weeks)-1)*17
a.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{end-28} 0;{end-28} 32;0 32;0 64;{end-28} 64;{end-28} 96;0 96" dur="24s" repeatCount="indefinite"/><path transform="translate(34 74)" fill="#facc15" d="M0 0 L7 -5 A9 9 0 1 0 7 5 Z"><animate attributeName="d" values="M0 0 L7 -5 A9 9 0 1 0 7 5 Z;M0 0 L9 -1 A9 9 0 1 0 9 1 Z;M0 0 L7 -5 A9 9 0 1 0 7 5 Z" dur=".4s" repeatCount="indefinite"/></path></g>')
save("contribution-arcade.svg",a)
b=start(300,"Isometric contribution skyline")
b.append(label(28,30,"CONTRIBUTION SKYLINE",20,"#67e8f9"))
b.append(label(28,53,"Daily activity · rolling year",14))
for x,w in enumerate(weeks):
    for d in reversed(w["contributionDays"]):
        y=(date.fromisoformat(d["date"]).weekday()+1)%7
        n=d["contributionCount"]
        px=30+x*16+y*8
        py=220-x*2+y*7
        h=3+int(85*n/maximum)
        c=color(n)
        b.append(f'<g transform="translate({px} {py})"><title>{d["date"]}: {n}</title><path d="M0 0 V{-h} L9 {-h-4} V-4 Z" fill="{c}" stroke="#080b16" stroke-width=".6"/><path d="M9 -4 V{-h-4} L15 {-h} V0 Z" fill="{c}" opacity=".65"/><path d="M0 {-h} L9 {-h-4} L15 {-h} L6 {-h+4} Z" fill="{c}" stroke="#a5b4fc" stroke-width=".4"/></g>')
save("contribution-skyline.svg",b)
