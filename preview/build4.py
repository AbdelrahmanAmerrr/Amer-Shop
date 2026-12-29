# -*- coding: utf-8 -*-
import json, io
d=json.load(open('/tmp/store.json'))
subs={s['id']:s['name'] for s in d['subs']}
vis=[p for p in d['prods'] if not p['archived']]
watch=[p for p in vis if p['category']=='men' and 'ساعة' in p['name']]
wallet=[p for p in vis if p['category']=='men' and 'محفظة' in p['name']]
menw=[p for p in watch if subs.get(p['subcategory_id'])=='ساعات رجالي']
womenw=[p for p in watch if subs.get(p['subcategory_id'])=='ساعات حريمي']
AR='٠١٢٣٤٥٦٧٨٩'
def num(n): return str(int(n)).translate(str.maketrans('0123456789',AR))
def n2(i): return num(i).rjust(2,'٠') if False else num(i).zfill(1).rjust(2,'٠')
# selection shown as a sample: lead = wallet (best photography), then 4 watches
sample=[wallet[0]]+menw[:2]+womenw[:2]
CSS=io.open('/workspace/chk/preview/acc3.css',encoding='utf-8').read()
CSS+='''
.ac2-lead{display:block;margin:14px 0 0;border:1px solid rgba(227,208,174,.35);border-radius:2px;overflow:hidden;background:#fff;aspect-ratio:3/2}
.ac2-lead img{display:block;width:100%;height:100%;object-fit:cover}
.ac2-cap{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:10px 12px;border-top:1px solid rgba(227,208,174,.35);background:#17233D}
.ac2-cap .ix{font-family:var(--font-display);font-size:9.5px;color:#E3D0AE;opacity:.6}
.ac2-cap .nm{flex:1;font-size:13px;font-weight:700;color:#F7ECDA}
.ac2-cap .pr{font-family:var(--font-display);font-size:15px;font-weight:800;color:#E3D0AE;white-space:nowrap}
.ac2-cap .pr small{font-size:9.5px;font-weight:400;opacity:.75}
.ac-row .ix{flex:0 0 auto;font-family:var(--font-display);font-size:9.5px;color:#E3D0AE;opacity:.55;min-width:14px}
.ac-light .ac2-cap{background:#F7ECDA;border-top-color:rgba(23,35,61,.18)}
.ac-light .ac2-cap .nm{color:#17233D}
.ac-light .ac2-cap .pr{color:#9C7222}
.ac-light .ac2-lead{border-color:rgba(23,35,61,.2)}
.ac-light .ac-row .ix{color:#9C7222;opacity:.7}
.ac2-more{display:block;margin:12px 0 0;font-size:11px;color:#E3D0AE;opacity:.85;text-decoration:none;text-align:center}
'''
def row(p,i):
    img=(p.get('images') or [''])[0]
    return (f'<a class="ac-row"><span class="ac-th"><img src="{img}" alt=""></span>'
            f'<span class="ac-nm">{p["name"]}</span>'
            f'<span class="ac-pr">{num(p["price"])} <small>ج.م</small></span></a>')
def lead(p):
    img=(p.get('images') or [''])[0]
    return (f'<a class="ac2-lead"><img src="{img}" alt=""></a>'
            f'<div class="ac2-cap"><span class="nm">{p["name"]}</span>'
            f'<span class="pr">{num(p["price"])} <small>ج.م</small></span></div>')
def panel(items, btn='شوف قسم الأكسسوارات', cls=''):
    leadp, rest = items[0], items[1:]
    words={2:'قطعتين مختارين',3:'تلات قطع مختارة',4:'أربع قطع مختارة',5:'خمس قطع مختارة'}
    meta = words.get(len(items), num(len(items))+' قطع مختارة')
    rows=''.join(row(p,i+2) for i,p in enumerate(rest))
    return (f'<section class="ac-panel {cls}"><div class="ac-title-en">ACCESSORIES</div>'
            f'<div class="ac-sub-ar">أكسسوارات</div><div class="ac-meta">{meta}</div>'
            f'{lead(leadp)}{rows}<a class="ac-btn">{btn}</a></section>')
p5=panel(sample)
p2=panel(sample[:2])
p3=panel(sample[:3])
head=('<link rel="preconnect" href="https://fonts.googleapis.com">'
      '<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@400..800&family=Almarai:wght@300;400;700;800&display=swap" rel="stylesheet">')
site=io.open('/workspace/chk/preview/site.css',encoding='utf-8').read()
io.open('/workspace/chk/preview/acc4.css','w',encoding='utf-8').write(CSS)
def doc(body):
    return (f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">{head}'
            f'<style>{site}</style><style>{CSS}</style></head><body>{body}</body></html>')
io.open('/workspace/chk/preview/acc4-5.html','w',encoding='utf-8').write(
    doc(f'<div class="lab">5 ITEMS &middot; NAVY</div><div class="pg">{p5}</div>'
        f'<div class="lab">5 ITEMS &middot; CREAM</div><div class="pg" style="background:#17233D;padding:1px 0">'
        f'{p5.replace("ac-panel","ac-panel ac-light")}</div>'))
io.open('/workspace/chk/preview/acc4-2.html','w',encoding='utf-8').write(
    doc(f'<div class="lab">2 ITEMS &middot; NAVY</div><div class="pg">{p2}</div>'
        f'<div class="lab">3 ITEMS &middot; NAVY</div><div class="pg">{p3}</div>'))
print('ok', [p['name'] for p in sample])
