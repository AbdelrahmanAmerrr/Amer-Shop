# -*- coding: utf-8 -*-
import json, io
d=json.load(open('/tmp/store.json'))
subs={s['id']:s['name'] for s in d['subs']}
acc=[p for p in d['prods'] if p['category'] in ('men','Hijab') and not p['archived']]
watch=[p for p in acc if 'ساعة' in p['name']]
wallet=[p for p in acc if 'محفظة' in p['name']]
menw=[p for p in watch if subs.get(p['subcategory_id'])=='ساعات رجالي']
womenw=[p for p in watch if subs.get(p['subcategory_id'])=='ساعات حريمي']
AR='٠١٢٣٤٥٦٧٨٩'
def num(n): return str(int(n)).translate(str.maketrans('0123456789',AR))
def row(p):
    img=(p.get('images') or [''])[0]
    return (f'<a class="ac-row"><span class="ac-th"><img src="{img}" alt=""></span>'
            f'<span class="ac-nm">{p["name"]}</span>'
            f'<span class="ac-pr">{num(p["price"])} <small>ج.م</small></span></a>')
def group(title,n,rows):
    return (f'<div class="ac-group"><span>{title} <i>{n}</i></span></div>' + ''.join(rows))
CSS='''
*{box-sizing:border-box}
body{margin:0;background:#F7ECDA;font-family:var(--font-body);width:390px}
.lab{background:#111;color:#D8D2C6;font:600 11px/1.6 ui-monospace,monospace;letter-spacing:.06em;padding:7px 14px;direction:ltr;text-align:left}
.ac-panel{position:relative;margin:16px 12px;padding:22px 18px 18px;background:#17233D;border-radius:2px;overflow:hidden}
.ac-panel:before{content:'';position:absolute;inset:7px;border:1px solid rgba(227,208,174,.35);border-radius:1px;pointer-events:none}
.ac-eyebrow{font-family:var(--font-display);font-size:9.5px;letter-spacing:.34em;color:#E3D0AE;opacity:.8;margin-bottom:6px}
.ac-panel h2{margin:0;font-family:var(--font-display);font-size:30px;font-weight:800;color:#F7ECDA;line-height:1.15}
.ac-meta{margin-top:7px;font-size:11.5px;color:#E3D0AE;opacity:.8}
.ac-rule{height:1px;background:rgba(227,208,174,.22);margin:15px 0 2px}
.ac-group{display:flex;align-items:baseline;gap:8px;margin:18px 0 2px}
.ac-group:first-of-type{margin-top:16px}
.ac-group span{font-family:var(--font-display);font-size:11px;font-weight:700;letter-spacing:.08em;color:#E3D0AE}
.ac-group i{font-style:normal;font-size:10px;color:#E3D0AE;opacity:.5;margin-inline-start:3px}
.ac-group:after{content:'';flex:1;height:1px;background:rgba(227,208,174,.18)}
.ac-row{display:flex;align-items:center;gap:11px;padding:9px 0;border-bottom:1px solid rgba(227,208,174,.13);text-decoration:none}
.ac-th{flex:0 0 40px;height:40px;border:1px solid rgba(227,208,174,.3);border-radius:1px;overflow:hidden;background:#fff}
.ac-th img{width:100%;height:100%;object-fit:cover;display:block}
.ac-nm{flex:1;font-size:12.5px;color:#F7ECDA;line-height:1.45;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.ac-pr{flex:0 0 auto;font-family:var(--font-display);font-size:14px;font-weight:800;color:#E3D0AE;white-space:nowrap}
.ac-pr small{font-size:9.5px;font-weight:400;opacity:.75}
.ac-more{display:inline-block;margin:9px 0 0;font-size:11px;color:#E3D0AE;opacity:.9;text-decoration:underline;text-decoration-color:rgba(227,208,174,.35);text-underline-offset:3px;letter-spacing:.02em}
.ac-btn{display:block;margin-top:16px;border:1px solid #E3D0AE;color:#F7ECDA;text-align:center;font-size:12.5px;font-weight:700;padding:11px;border-radius:2px;text-decoration:none;letter-spacing:.02em}
.ac-btn:hover{background:rgba(227,208,174,.1)}
/* dark page variant: the panel becomes cream */
.ac-light{background:#F7ECDA}
.ac-light:before{border-color:rgba(23,35,61,.28)}
.ac-light h2{color:#17233D}
.ac-light .ac-eyebrow,.ac-light .ac-meta,.ac-light .ac-group span,.ac-light .ac-group i,.ac-light .ac-pr,.ac-light .ac-more{color:#9C7222}
.ac-light .ac-group i{opacity:.7}
.ac-light .ac-group:after,.ac-light .ac-rule{background:rgba(23,35,61,.16)}
.ac-light .ac-row{border-bottom-color:rgba(23,35,61,.12)}
.ac-light .ac-th{border-color:rgba(23,35,61,.22)}
.ac-light .ac-nm{color:#17233D}
.ac-light .ac-btn{border-color:#9C7222;color:#17233D}
body.darkpage{background:#17233D}
'''
def panel(rows_html, meta, btn, cls=''):
    return (f'<section class="ac-panel {cls}">'
            f'<div class="ac-eyebrow">ACCESSORIES</div><h2>أكسسوارات</h2>'
            f'<div class="ac-meta">{meta}</div>'
            f'{rows_html}<a class="ac-btn">{btn}</a></section>')
# BLOCK (home block: 3 groups, trimmed)
block_rows=(group('ساعات رجالي',num(len(menw)),[row(p) for p in menw[:4]])+
            '<a class="ac-more">+ ٧ قطع تانية</a>'+
            group('ساعات حريمي',num(len(womenw)),[row(p) for p in womenw[:2]])+
            '<a class="ac-more">+ قطعتين</a>'+
            group('محافظ',num(len(wallet)),[row(p) for p in wallet]))
meta=f'{num(len(watch)+len(wallet))} قطعة · {num(3)} أنواع'
block=panel(block_rows,meta,'شوف كل الأكسسوارات')
# PAGE (all rows)
page_rows=(group('ساعات رجالي',num(len(menw)),[row(p) for p in menw])+
           group('ساعات حريمي',num(len(womenw)),[row(p) for p in womenw])+
           group('محافظ',num(len(wallet)),[row(p) for p in wallet]))
page=panel(page_rows,meta,'اسأل على قطعة على واتساب')
head=('<link rel="preconnect" href="https://fonts.googleapis.com">'
      '<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@400..800&family=Almarai:wght@300;400;700;800&display=swap" rel="stylesheet">')
io.open('/workspace/chk/preview/acc2.css','w',encoding='utf-8').write(CSS)
def doc(body,extra=''):
    return f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">{head}<style>{CSS}{extra}</style></head><body>{body}</body></html>'
io.open('/workspace/chk/preview/acc2-block.html','w',encoding='utf-8').write(
    doc(f'<div class="lab">HOME BLOCK &middot; LIGHT</div>{block}<div class="lab">HOME BLOCK &middot; DARK</div><div style="background:#17233D;padding:1px 0">{block.replace("ac-panel","ac-panel ac-light")}</div>'))
io.open('/workspace/chk/preview/acc2-page.html','w',encoding='utf-8').write(
    doc(f'<div class="lab">PAGE &middot; LIGHT</div>{page}<div class="lab">PAGE &middot; DARK</div><div style="background:#17233D;padding:1px 0">{page.replace("ac-panel","ac-panel ac-light")}</div>'))
print('built block rows', len(menw[:4])+len(womenw[:2])+len(wallet), 'page rows', len(menw)+len(womenw)+len(wallet))
