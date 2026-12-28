import json, datetime as dt, sys, os
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
P = json.load(open(src))['prices']
D = {}
for t, v in P:
    k = dt.datetime.fromtimestamp(t/1000, dt.UTC).date()
    D[k] = v
days = sorted(k for k in D if k.year == 2026)

W, H = 1080, 1350
def page(bg, label, title, big, body, source):
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;width:{W}px;height:{H}px;font-family:Inter,sans-serif;color:#fff;background:{bg};overflow:hidden}}
.wrap{{padding:80px 72px;box-sizing:border-box;height:100%;display:flex;flex-direction:column}}
.label{{font-size:28px;letter-spacing:6px;font-weight:700;opacity:.75}}
.title{{font-size:78px;font-weight:900;line-height:1.02;margin-top:28px}}
.big{{font-size:150px;font-weight:900;line-height:1;margin-top:30px;letter-spacing:-4px}}
.sub{{font-size:38px;font-weight:600;opacity:.9;margin-top:14px;line-height:1.25}}
.body{{flex:1;display:flex;align-items:center}}
.src{{font-size:24px;opacity:.6}}
svg text{{font-family:Inter,sans-serif}}
</style></head><body><div class="wrap">
<div class="label">CRYPTO WRAPPED 2026</div>
<div class="title">{title}</div>{big}
<div class="body">{body}</div>
<div class="src">{source}</div></div></body></html>'''

def line_chart(ds, w=936, h=640, marks=(), color='#fff', ymin=None, ymax=None, notes=()):
    vals = [D[d] for d in ds]
    lo = ymin or min(vals)*0.95; hi = ymax or max(vals)*1.05
    pl, pr, pt, pb = 10, 10, 130, 70
    X = lambda i: pl + i*(w-pl-pr)/(len(ds)-1)
    Y = lambda v: pt + (hi-v)*(h-pt-pb)/(hi-lo)
    pts = ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(vals))
    area = f'{X(0):.1f},{h-pb} ' + pts + f' {X(len(ds)-1):.1f},{h-pb}'
    s = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
         f'<polygon points="{area}" fill="{color}" opacity=".12"/>',
         f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="6" stroke-linejoin="round"/>']
    # month ticks
    seen = set()
    for i, d in enumerate(ds):
        m = d.strftime('%b')
        if d.day == 1 or (i == 0):
            if m in seen: continue
            seen.add(m)
            if len(ds) > 60 and d.month % 2 == 0: continue
            s.append(f'<text x="{X(i):.0f}" y="{h-20}" font-size="24" fill="#fff" opacity=".6" text-anchor="{"start" if i==0 else "middle"}">{m if len(ds)>60 else d.strftime("%d %b")}</text>')
    for d, txt, col, anchor in marks:
        i = ds.index(d); x = X(i); y = Y(D[d])
        s.append(f'<line x1="{x:.0f}" y1="{pt-50}" x2="{x:.0f}" y2="{h-pb}" stroke="{col}" stroke-width="3" stroke-dasharray="8 8"/>')
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="12" fill="{col}" stroke="#fff" stroke-width="4"/>')
        dx = {'start':12,'end':-12,'middle':0}[anchor]
        for j, ln in enumerate(txt.split('|')):
            s.append(f'<text x="{x+dx:.0f}" y="{30+j*34}" font-size="28" font-weight="800" fill="{col}" text-anchor="{anchor}">{ln}</text>')
    for d, txt, pos in notes:
        i = ds.index(d); x = X(i); y = Y(D[d])
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="#fff"/>')
        anchor = 'end' if x > w*0.7 else ('start' if x < w*0.3 else 'middle')
        dx = {'end':-16,'start':16,'middle':0}[anchor]
        yy = y-26 if pos=='up' else y+48
        s.append(f'<text x="{x+dx:.0f}" y="{yy:.0f}" font-size="30" font-weight="800" fill="#fff" text-anchor="{anchor}">{txt}</text>')
    s.append('</svg>')
    return ''.join(s)

def k(v): return f'${v/1000:.1f}k'
d = dt.date
cards = {}

# 1 Fed
body = line_chart(days, marks=[
    (d(2026,2,28), 'Iran war|oil ↑', '#ffd166', 'start'),
    (d(2026,9,16), 'Sep 16 hike|3.75–4.00%', '#ff6b6b', 'end'),
    (d(2026,12,9), 'Dec 9 hike|4.00–4.25%', '#ff6b6b', 'end')], ymin=35000, ymax=110000)
cards['01-fed'] = page('linear-gradient(160deg,#1d2b64,#5b247a)', '', 'Top artist:<br>the Fed',
    '<div class="sub">Rates went up twice in 2026.<br>Bitcoin price (USD), daily</div>', body,
    'Rates: Federal Reserve, Sep 16 & Dec 9, 2026 · BTC: CoinGecko')

# 2 CLARITY vote
def bars(items, maxv, line=None, unit=''):
    w, h = 936, 620; bw = 220; gap = (w - bw*len(items))/(len(items)+1)
    s = [f'<svg width="{w}" height="{h}">']
    base = h-80; top = 80
    for i,(lab,val,col,txt) in enumerate(items):
        x = gap + i*(bw+gap); bh = (base-top)*val/maxv
        s.append(f'<rect x="{x:.0f}" y="{base-bh:.0f}" width="{bw}" height="{bh:.0f}" rx="18" fill="{col}"/>')
        s.append(f'<text x="{x+bw/2:.0f}" y="{base-bh-22:.0f}" font-size="56" font-weight="900" fill="#fff" text-anchor="middle">{txt}</text>')
        s.append(f'<text x="{x+bw/2:.0f}" y="{base+50:.0f}" font-size="30" font-weight="700" fill="#fff" opacity=".8" text-anchor="middle">{lab}</text>')
    if line:
        v, lab = line; y = base-(base-top)*v/maxv
        s.append(f'<line x1="0" y1="{y:.0f}" x2="{w}" y2="{y:.0f}" stroke="#ffd166" stroke-width="5" stroke-dasharray="14 10"/>')
        s.append(f'<text x="0" y="{y-16:.0f}" font-size="32" font-weight="800" fill="#ffd166" text-anchor="start">{lab}</text>')
    s.append('</svg>'); return ''.join(s)

cards['02-clarity'] = page('linear-gradient(160deg,#3a1c71,#d76d77)', '', 'Biggest heartbreak:<br>CLARITY Act',
    '<div class="sub">Senate vote to start debate, Sep 15</div>',
    bars([('Yes',49,'#ffffffcc','49'),('No',50,'#ff4d6d','50')], 70, (60,'60 votes needed')),
    'Source: The Block, Sep 15, 2026')

cards['03-binance'] = page('linear-gradient(160deg,#141e30,#8e0e00)', '', 'Most shocking moment:<br>Binance hack',
    '<div class="big">$6.3B</div><div class="sub">stolen in about 20 minutes</div>',
    bars([('Bybit 2025',1.5,'#ffffff88','$1.5B'),('Binance 2026',6.3,'#f3ba2f','$6.3B')], 7.5),
    'Biggest crypto hack ever · All 2026 thefts: $10B+ (Chainalysis) · Al Jazeera, Oct 30, 2026')

cards['04-etf'] = page('linear-gradient(160deg,#0f2027,#2c5364)', '', 'On repeat:<br>ETF outflows',
    '<div class="sub">US spot Bitcoin ETFs, net flows</div>',
    bars([('2024 + 2025',56.6,'#06d6a0','+$56.6B'),('2026',7.5,'#ff4d6d','−$7.5B')], 65),
    'First year with net outflows · Worst month: Nov, −$6.2B · Benzinga, Crypto Briefing (to Dec 22)')

cards['05-saylor'] = page('linear-gradient(160deg,#232526,#e65c00)', '', 'Plot twist:<br>Saylor sold',
    '<div class="big">~7,000 BTC</div><div class="sub">Strategy sold Bitcoin for the first time in years</div>',
    bars([('May',32,'#fff','32'),('Jul',3588,'#ffb703','3,588'),('Aug',3328,'#ffb703','3,328')], 4200),
    'BTC sold per month · Strategy filings via Fortune, Bloomberg Law')

qd = [x for x in days if d(2026,11,24) <= x <= d(2026,12,14)]
cards['06-quantum'] = page('linear-gradient(160deg,#000000,#434343)', '', 'Scariest track:<br>quantum',
    '<div class="sub">Bitcoin price (USD), daily · intraday low ~$40.8k</div>',
    line_chart(qd, marks=[(d(2026,12,2),'NSA warning|Dec 2','#a0c4ff','end')],
               notes=[(d(2026,12,6), k(D[d(2026,12,6)]),'down')], ymin=35000, ymax=68000, color='#a0c4ff'),
    'NSA post-quantum advisory, Dec 2, 2026 · BTC: CoinGecko')

last = days[-1]; first = days[0]
ch = (D[last]/D[first]-1)*100
cards['07-year'] = page('linear-gradient(160deg,#41295a,#2f0743)', '', 'Year total:<br>Bitcoin',
    f'<div class="big">{ch:.0f}%</div><div class="sub">{k(D[first])} on Jan 1 → {k(D[last])} now</div>',
    line_chart(days, notes=[(d(2026,1,15), 'peak '+k(D[d(2026,1,15)]),'up'), (d(2026,12,6), 'low '+k(D[d(2026,12,6)]),'down') ],
               ymin=35000, ymax=110000, color='#ff8fab'),
    f'BTC daily, CoinGecko, through {last:%b %d, %Y}')


rows = [('Apr 1','Iran speech','Hit Iran “extremely hard”','−2.2%'),
        ('late May','Crypto promise','“We will never let crypto down”','−$2,000'),
        ('Dec 11','Fed comment','Fed is “killing the market”','→ $46.4k')]
rb = ''.join(f'''<div style="border-top:2px solid #ffffff40;padding:34px 0;display:flex;gap:30px;align-items:center">
<div style="width:170px;font-size:30px;font-weight:800;opacity:.75">{a}</div>
<div style="flex:1"><div style="font-size:28px;font-weight:700;opacity:.7">{b}</div><div style="font-size:40px;font-weight:800;line-height:1.15;margin-top:6px">{c}</div></div>
<div style="font-size:48px;font-weight:900;color:#ff6b6b;white-space:nowrap">{e}</div></div>''' for a,b,c,e in rows)
cards['01b-trump'] = page('linear-gradient(160deg,#0b1f4d,#9b1c31)', '', 'Featured artist:<br>Trump',
    '<div class="sub">What Bitcoin did after he spoke</div>', f'<div style="width:100%">{rb}</div>',
    'CoinDesk (Apr 2), Yahoo Finance (May), Bitcoin.com (Dec 11)')

for n, html in cards.items():
    open(f'{out}/{n}.html','w').write(html)
print(len(cards), 'cards; change', round(ch,1))
