# -*- coding: utf-8 -*-
import json, io
d=json.load(open('/tmp/store.json'))
vis=[p for p in d['prods'] if not p['archived']]
perf=[p for p in vis if p['category']=='perfume']
hij=[p for p in vis if p['category']=='Hijab']
AR='٠١٢٣٤٥٦٧٨٩'
def num(n): return str(int(n)).translate(str.maketrans('0123456789',AR))
CSS=io.open('/workspace/chk/preview/acc4.css',encoding='utf-8').read()
CSS+='''
.ac-empty{margin:18px 0 0;border:1px solid rgba(227,208,174,.32);border-radius:2px;padding:26px 18px 24px;text-align:center;background:rgba(255,255,255,.02)}
.ac-empty svg{display:block;margin:0 auto 14px;opacity:.9}
.ac-empty b{display:block;font-family:var(--font-display);font-size:14.5px;font-weight:800;color:#F7ECDA;letter-spacing:.01em}
.ac-empty span{display:block;margin-top:7px;font-size:12px;line-height:1.7;color:#E3D0AE;opacity:.8}
.ac-light .ac-empty{border-color:rgba(23,35,61,.2);background:rgba(23,35,61,.02)}
.ac-light .ac-empty b{color:#17233D}
.ac-light .ac-empty span{color:#9C7222}
.ac-light .ac-empty svg{stroke:#9C7222}
'''
WATCH=('<svg viewBox="0 0 48 48" width="44" height="44" fill="none" stroke="#E3D0AE" stroke-width="1.3" '
       'stroke-linecap="round"><rect x="19" y="3.5" width="10" height="7" rx="2"/>'
       '<rect x="19" y="37.5" width="10" height="7" rx="2"/><circle cx="24" cy="24" r="11.5"/>'
       '<path d="M24 18.5V24l4 2.6"/></svg>')
def panel_empty(cls='', btn='كلّمنا على واتساب'):
    return (f'<section class="ac-panel {cls}"><div class="ac-title-en">ACCESSORIES</div>'
            f'<div class="ac-sub-ar">أكسسوارات</div>'
            f'<div class="ac-empty">{WATCH}<b>لسه بنجهّز القسم</b>'
            f'<span>أول ما نضيف قطع هتلاقيها هنا.<br>ولو بتدور على حاجة معينة، كلّمنا.</span></div>'
            f'<a class="ac-btn">{btn}</a></section>')
# home categories list: third row, empty section -> «قريبًا» instead of a count
def img1(lst):
    for p in lst:
        if p.get('images'): return p['images'][0]
    return ''
cats=[('عطور',num(len(perf))+' منتج',img1(perf),'01'),
      ('طرح',num(len(hij))+' منتج',img1(hij),'02'),
      ('ACCESSORIES','قريبًا','','03')]
def catrow(name,count,img,n):
    th=(f'<span class="dct"><img src="{img}" alt=""></span>' if img else
        '<span class="dct" style="color:#9C7222">'+WATCH.replace('width="44" height="44"','width="26" height="26"').replace('#E3D0AE','#9C7222')+'</span>')
    style='font-family:system-ui,Arial,sans-serif;letter-spacing:.04em;' if name=='ACCESSORIES' else ''
    return (f'<a class="dc-cat" href="#/accessories">{th}'
            f'<b style="{style}">{name}</b><em>{count}</em><span class="dcnum">{n}</span></a>')
home=('<div class="wrap"><div class="dc-sechead"><h2>الأقسام</h2><a href="#/products">الكل ⟵</a></div>'
      +''.join(catrow(*c) for c in cats)+'</div>')
head=('<link rel="preconnect" href="https://fonts.googleapis.com">'
      '<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@400..800&family=Almarai:wght@300;400;700;800&display=swap" rel="stylesheet">')
site=io.open('/workspace/chk/preview/site.css',encoding='utf-8').read()
io.open('/workspace/chk/preview/acc5.css','w',encoding='utf-8').write(CSS)
def doc(body):
    return (f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">{head}'
            f'<style>{site}</style><style>{CSS}</style></head><body>{body}</body></html>')
io.open('/workspace/chk/preview/acc5-empty.html','w',encoding='utf-8').write(
    doc(f'<div class="lab">EMPTY &middot; NAVY</div><div class="pg">{panel_empty()}</div>'
        f'<div class="lab">EMPTY &middot; CREAM</div><div class="pg" style="background:#17233D;padding:1px 0">'
        f'{panel_empty("ac-light")}</div>'))
io.open('/workspace/chk/preview/acc5-home.html','w',encoding='utf-8').write(
    doc(f'<div class="lab">HOME &middot; CATEGORIES</div>{home}'))
print('ok')
