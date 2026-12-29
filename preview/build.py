# -*- coding: utf-8 -*-
import json, io, re
SRC='/workspace/amershop-fresh/index.html'
OUT='/workspace/chk/preview/accessories.html'
d=json.load(open('/tmp/store.json'))
subs={s['id']:s['name'] for s in d['subs']}
acc=[p for p in d['prods'] if p['category'] in ('men','Hijab') and not p['archived']]
watch=[p for p in acc if 'ساعة' in p['name']]
wallet=[p for p in acc if 'محفظة' in p['name']]
menw=[p for p in watch if subs.get(p['subcategory_id'])=='ساعات رجالي']
womenw=[p for p in watch if subs.get(p['subcategory_id'])=='ساعات حريمي']
AR='٠١٢٣٤٥٦٧٨٩'
def num(n): return str(int(n)).translate(str.maketrans('0123456789',AR))
def price(n): return num(n)+' ج.م'
WL=wallet[0]
def card(p):
    img=(p.get('images') or [''])[0]
    return ('<article class="card"><a class="acc-link"><div class="thumb">'
            f'<img src="{img}" alt=""></div><div class="body"><h4>{p["name"]}</h4>'
            f'<div class="price-row"><span class="price">{price(p["price"])}</span></div></div></a></article>')
def head(sub, link='شوف الكل'):
    return f'<div class="acc-head"><div><h2>أكسسوارات</h2><p>{sub}</p></div><a class="acc-all">{link} <span class="arr">←</span></a></div>'
chips=('<div class="acc-chips"><span class="acc-chip on">الكل</span>'
       '<span class="acc-chip">ساعات رجالي</span><span class="acc-chip">ساعات حريمي</span>'
       '<span class="acc-chip">محافظ</span></div>')
rail=[WL]+menw+womenw
A=(f'<section class="acc-sec accA" id="dirA-L">{head("ساعات ومحافظ — قطعة تكمّل اللوك")}{chips}'
   f'<div class="acc-rail">{"".join(card(p) for p in rail)}</div></section>')
feat2=sorted([p for p in watch if len(p.get('images') or [])>=2], key=lambda p:-len(p['images']))[:2]
B=(f'<section class="acc-sec accB" id="dirB-L">{head("قطع مختارة تكمّل إطلالتك")}'
   f'<div class="accB-feat"><div class="accB-img"><img src="{WL["images"][0]}" alt=""></div>'
   f'<div class="accB-txt"><span class="accB-chip">الأكثر طلبًا</span><h3>{WL["name"]}</h3>'
   f'<div class="accB-price">{price(WL["price"])}</div><span class="accB-cta">شوف المنتج</span></div></div>'
   f'<div class="accB-grid">{"".join(card(p) for p in feat2)}</div></section>')
def tile(img,label,count):
    return (f'<a class="accC-tile"><div class="accC-img"><img src="{img}" alt=""></div>'
            f'<div class="accC-meta"><b>{label}</b><small>{count}</small></div></a>')
C=(f'<section class="acc-sec accC" id="dirC-L">{head("اختار اللي يناسبك","اتفرج على القسم")}'
   f'<div class="accC-row">{tile(menw[0]["images"][0],"ساعات رجالي",num(len(menw))+" قطعة")}'
   f'{tile(womenw[0]["images"][0],"ساعات حريمي",num(len(womenw))+" قطع")}'
   f'{tile(WL["images"][0],"محافظ",num(len(wallet))+" قطعة")}</div></section>')
def dark(h): return h.replace('-L"','-D"').replace('acc-sec','acc-sec acc-dark')
src=io.open(SRC,encoding='utf-8').read()
css='\n'.join(re.findall(r'<style[^>]*>(.*?)</style>',src,re.S))
io.open('/workspace/chk/preview/site.css','w',encoding='utf-8').write(css)
MY=io.open('/workspace/chk/preview/acc.css',encoding='utf-8').read()
html=f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@400..800&family=Almarai:wght@300;400;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css"><style>{MY}</style></head><body class="acc-page">
<div class="lab">A &middot; shelf rail &middot; LIGHT</div>{A}
<div class="lab">A &middot; shelf rail &middot; DARK</div>{dark(A)}
<div class="lab">B &middot; hero + two &middot; LIGHT</div>{B}
<div class="lab">B &middot; hero + two &middot; DARK</div>{dark(B)}
<div class="lab">C &middot; three doors &middot; LIGHT</div>{C}
<div class="lab">C &middot; three doors &middot; DARK</div>{dark(C)}
</body></html>'''
io.open(OUT,'w',encoding='utf-8').write(html)
print('built', len(html), 'rail', len(rail), 'feat2', [p['name'] for p in feat2])
