# -*- coding: utf-8 -*-
import json, io, re
d=json.load(open('/tmp/store.json'))
subs={s['id']:s['name'] for s in d['subs']}
prods=d['prods']
vis=[p for p in prods if not p['archived']]
perf=[p for p in vis if p['category']=='perfume']
hij=[p for p in vis if p['category']=='Hijab']
watch=[p for p in vis if p['category']=='men' and 'ساعة' in p['name']]
wallet=[p for p in vis if p['category']=='men' and 'محفظة' in p['name']]
menw=[p for p in watch if subs.get(p['subcategory_id'])=='ساعات رجالي']
womenw=[p for p in watch if subs.get(p['subcategory_id'])=='ساعات حريمي']
acc=watch+wallet
AR='٠١٢٣٤٥٦٧٨٩'
def num(n): return str(int(n)).translate(str.maketrans('0123456789',AR))
def price(n): return num(n)
def row(p):
    img=(p.get('images') or [''])[0]
    return (f'<a class="ac-row"><span class="ac-th"><img src="{img}" alt=""></span>'
            f'<span class="ac-nm">{p["name"]}</span><span class="ac-pr">{price(p["price"])} <small>ج.م</small></span></a>')
def group(t,n,rows): return f'<div class="ac-group"><span>{t} <i>{n}</i></span></div>'+''.join(rows)
CSS=io.open('/workspace/chk/preview/acc2.css',encoding='utf-8').read()
CSS+='''
/* index panel: English title first, Arabic as a small line under it */
.ac-title-en{font-family:system-ui,'Segoe UI',Roboto,Arial,sans-serif;font-size:27px;font-weight:800;letter-spacing:.06em;color:#F7ECDA;line-height:1.1}
.ac-sub-ar{font-family:var(--font-display);font-size:12px;color:#E3D0AE;opacity:.85;margin-top:5px;letter-spacing:.02em}
.ac-light .ac-title-en{color:#17233D}
.ac-light .ac-sub-ar{color:#9C7222}
/* store page chrome (approximation of the real page header) */
.store-top{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 16px;background:#F7ECDA;border-bottom:1px solid #E3D6BE}
.back{display:inline-flex;align-items:center;gap:6px;border:1px solid #E3D6BE;background:#FDF8EF;border-radius:6px;padding:8px 12px;font:700 12.5px var(--font-body);color:#17233D}
.store-top .ttl{font-family:system-ui,Arial,sans-serif;font-weight:800;letter-spacing:.08em;font-size:13px;color:#17233D}
'''
def panel(rows_html, meta, btn, cls=''):
    return (f'<section class="ac-panel {cls}">'
            f'<div class="ac-title-en">ACCESSORIES</div><div class="ac-sub-ar">أكسسوارات</div>'
            f'<div class="ac-meta">{meta}</div>{rows_html}<a class="ac-btn">{btn}</a></section>')
meta=f'{num(len(acc))} قطعة · {num(3)} أنواع'
block_rows=(group('ساعات رجالي',num(len(menw)),[row(p) for p in menw[:4]])+'<a class="ac-more">+ ٧ قطع تانية</a>'
            +group('ساعات حريمي',num(len(womenw)),[row(p) for p in womenw[:2]])+'<a class="ac-more">+ قطعتين</a>'
            +group('محافظ',num(len(wallet)),[row(p) for p in wallet]))
page_rows=(group('ساعات رجالي',num(len(menw)),[row(p) for p in menw])
           +group('ساعات حريمي',num(len(womenw)),[row(p) for p in womenw])
           +group('محافظ',num(len(wallet)),[row(p) for p in wallet]))
def img1(lst):
    for p in lst:
        if p.get('images'): return p['images'][0]
    return ''
# --- home: the store's own «الأقسام» list, now with three rows
cats=[('عطور',num(len(perf))+' منتج',img1(perf),'01','#/products?cat=perfume'),
      ('طرح',num(len(hij))+' منتج',img1(hij),'02','#/products?cat=Hijab'),
      ('ACCESSORIES',num(len(acc))+' منتج',img1(wallet),'03','#/accessories')]
def catrow(name,count,img,n,href):
    return (f'<a class="dc-cat" href="{href}"><span class="dct"><img src="{img}" alt=""></span>'
            f'<b style="{ "font-family:system-ui,Arial,sans-serif;letter-spacing:.04em;" if name=="ACCESSORIES" else ""}">{name}</b>'
            f'<em>{count}</em><span class="dcnum">{n}</span></a>')
home=(f'<div class="wrap"><div class="dc-sechead"><h2>الأقسام</h2><a href="#/products">الكل ⟵</a></div>'
      +''.join(catrow(*c) for c in cats)+'</div>')
page=(f'<div class="store-top"><span class="back">← رجوع</span><span class="ttl">ACCESSORIES</span><span style="width:64px"></span></div>'
      +panel(page_rows,meta,'اسأل على قطعة على واتساب'))
head=('<link rel="preconnect" href="https://fonts.googleapis.com">'
      '<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@400..800&family=Almarai:wght@300;400;700;800&display=swap" rel="stylesheet">')
site=io.open('/workspace/chk/preview/site.css',encoding='utf-8').read()
io.open('/workspace/chk/preview/acc3.css','w',encoding='utf-8').write(CSS)
def doc(body,withsite=True):
    return (f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">{head}'
            f'<style>{site if withsite else ""}</style><style>{CSS}</style></head><body>{body}</body></html>')
io.open('/workspace/chk/preview/acc3-home.html','w',encoding='utf-8').write(doc(f'<div class="lab">HOME &middot; CATEGORIES</div>{home}'))
io.open('/workspace/chk/preview/acc3-page.html','w',encoding='utf-8').write(
    doc(f'<div class="lab">PAGE &middot; NAVY</div><div class="pg">{page}</div><div class="lab">PAGE &middot; CREAM</div>'
        f'<div style="background:#17233D;padding:1px 0">'
        f'<div class="pg">{page.replace("ac-panel","ac-panel ac-light")}</div></div>'))
print('ok', len(perf), len(hij), len(acc))
