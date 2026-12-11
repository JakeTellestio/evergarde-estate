# Evergarde print cards: A6 single + A4 4-up (cut lines). Usage: python3 cards.py <card> [qr_url]
import sys,qrcode,qrcode.image.svg,io,base64,os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
def qr_svg(url):
  img=qrcode.make(url,image_factory=qrcode.image.svg.SvgPathImage,box_size=10,border=1)
  b=io.BytesIO();img.save(b);return b.getvalue().decode().split('?>',1)[-1]
LOGO='data:image/png;base64,'+base64.b64encode(open(os.path.join(HERE,'logo_t.png'),'rb').read()).decode()
CSS='''
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Source+Sans+3:wght@400;600;700&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
.card{width:105mm;height:148mm;background:#faf7f1;color:#171916;font-family:'Source Sans 3',sans-serif;position:relative;overflow:hidden;display:flex;flex-direction:column;align-items:center;text-align:center}
.frame{position:absolute;top:5mm;left:5mm;right:5mm;bottom:21mm;border:0.35mm solid #C4A57B;pointer-events:none}
.logo{width:56mm;margin-top:9mm;mix-blend-mode:multiply}
.eyebrow{font-size:7.5pt;letter-spacing:0.25em;text-transform:uppercase;color:#a88b63;font-weight:600;margin-top:3mm}
h1{font-family:'Cormorant Garamond',serif;font-weight:600;font-size:21pt;line-height:1.05;color:#1F2E26;margin:2mm 10mm 0}
p{font-size:9.5pt;line-height:1.35;color:#3a3d38;margin:2.5mm 12mm 0}
.qr{width:30mm;height:30mm;margin-top:4mm;background:#fff;padding:1.5mm;border:0.3mm solid #e8e2d6}
.qr svg{width:100%;height:100%;display:block}
.ph{width:30mm;height:30mm;margin-top:4mm;border:0.5mm dashed #B4707A;display:flex;align-items:center;justify-content:center;font-size:8pt;color:#B4707A;padding:2mm}
.small{font-size:8pt;color:#5c6458;margin-top:2mm}
.band{position:absolute;left:0;right:0;bottom:0;height:17mm;background:#1F2E26;color:#F4F1EA;display:flex;flex-direction:column;justify-content:center;font-size:7.8pt;line-height:1.4;letter-spacing:0.02em}
.band b{color:#d4b892;font-weight:600}
.big{font-family:'Cormorant Garamond',serif;font-size:30pt;color:#B4707A;font-weight:600;line-height:1}
.line{border-bottom:0.3mm solid #8B9483;width:60mm;height:6mm;margin:0 auto}
.lab{font-size:7.5pt;letter-spacing:0.15em;text-transform:uppercase;color:#6a7264;margin-top:1.5mm}
.sheet{width:210mm;height:297mm;display:grid;grid-template-columns:105mm 105mm;grid-template-rows:148.5mm 148.5mm;position:relative}
.sheet .card{height:148.5mm}
.cut{position:absolute;background:none;border:0 dashed #bbb}
'''
FOOT='<div class="band"><div><b>Briar Café</b> · Evergarde Estate · 36 Main Road, Hogsback</div><div>Fri to Tue 10am to 4pm · WhatsApp 083 302 7911 · evergarde.estate</div></div>'
def qr_or_ph(url,ph):
  return f'<div class="qr">{qr_svg(url)}</div>' if url else f'<div class="ph">{ph}</div>'
def card(kind,url=None,**kw):
  if kind=='review':
    body=f'''<img class="logo" src="{LOGO}"><div class="eyebrow">Briar Café</div>
<h1>Enjoyed your visit?</h1>
<p>We are a new garden café and every review helps other visitors find us. Scan to leave a few words. Thank you!</p>
{qr_or_ph(url,"QR code for our review page")}
<div class="small">Scan to review us on Tripadvisor</div>'''
  elif kind=='bnb':
    body=f'''<img class="logo" src="{LOGO}" style="width:48mm"><div class="eyebrow">Stayed in Hogsback?</div>
<h1>A free mini milk tart with any coffee</h1>
<p>Bring this card to Briar Café, our garden café in the old gardens of Evergarde Estate, and enjoy a mini milk tart on us with any coffee.</p>
{qr_or_ph(url,"Map QR")}
<div class="small">Scan for directions</div>'''
  elif kind=='letter':
    body=f'''<img class="logo" src="{LOGO}"><div class="eyebrow">The Evergarde garden letter</div>
<h1>Join our garden letter</h1>
<p>Once a month: what is flowering, new on the Briar menu, Rosehip finds, stays and events at Evergarde. No spam, unsubscribe any time.</p>
{qr_or_ph(url,"QR to sign-up page")}
<div class="small">Scan to join</div>'''
  return f'<div class="card"><div class="frame"></div>{body}{FOOT}</div>'
def render(html,out,w,h):
  doc=f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}@page{{size:{w} {h};margin:0}}</style></head><body>{html}</body></html>'
  with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.set_content(doc,wait_until='networkidle')
    pg.evaluate('document.fonts.ready');pg.pdf(path=out,width=w,height=h,print_background=True)
    pg.set_viewport_size({'width':800,'height':1100});pg.screenshot(path=out.replace('.pdf','.png'),full_page=True);b.close()
def sheet(c):
  cuts='<div style="position:absolute;left:105mm;top:0;bottom:0;border-left:0.2mm dashed #999"></div><div style="position:absolute;top:148.5mm;left:0;right:0;border-top:0.2mm dashed #999"></div>'
  return f'<div class="sheet">{c*4}{cuts}</div>'
if __name__=='__main__':
  kind=sys.argv[1];url=sys.argv[2] if len(sys.argv)>2 else None
  names={'review':'Briar review card','bnb':'Briar B and B partner card','letter':'Briar garden letter card'}
  c=card(kind,url)
  render(c,f'{names[kind]} A6.pdf','105mm','148mm')
  render(sheet(c),f'{names[kind]} A4 4-up.pdf','210mm','297mm')
