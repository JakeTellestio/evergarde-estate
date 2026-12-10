# Briar gift vouchers: numbered A6 landscape vouchers, 4 per A4, plus a register page.
# Usage: python3 vouchers.py <first_number> <count_per_value>   e.g. 1 10  -> EV-0001..EV-0040
import sys,os
from cards import CSS,LOGO,render
first=int(sys.argv[1]) if len(sys.argv)>1 else 1; per=int(sys.argv[2]) if len(sys.argv)>2 else 10
VCSS='''
.v{width:148.5mm;height:105mm;background:#faf7f1;position:relative;font-family:'Source Sans 3',sans-serif;color:#171916;overflow:hidden}
.v .fr{position:absolute;inset:5mm;border:0.35mm solid #C4A57B}
.v .side{position:absolute;left:0;top:0;bottom:0;width:44mm;background:#1F2E26;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#F4F1EA;text-align:center}
.v .side img{width:36mm;filter:invert(1);opacity:0.95}
.v .side .t{font-size:7pt;letter-spacing:0.22em;text-transform:uppercase;color:#d4b892;margin-top:3mm}
.v .main{position:absolute;left:52mm;right:9mm;top:9mm;bottom:8mm;display:flex;flex-direction:column}
.v .eb{font-size:7.5pt;letter-spacing:0.25em;text-transform:uppercase;color:#a88b63;font-weight:600}
.v h2{font-family:'Cormorant Garamond',serif;font-weight:600;font-size:22pt;color:#1F2E26;line-height:1;margin-top:1mm}
.v .amt{font-variant-numeric:lining-nums;font-family:'Cormorant Garamond',serif;font-size:30pt;color:#B4707A;font-weight:600;line-height:1.1;margin-top:1.5mm}
.v .amt.open{font-size:13pt;color:#3a3d38;font-family:'Source Sans 3',sans-serif;margin-top:4mm}
.v .row{display:flex;gap:4mm;margin-top:2.6mm;font-size:8pt;color:#5c6458;align-items:flex-end}
.v .row span{white-space:nowrap}
.v .row i{flex:1;border-bottom:0.3mm solid #8B9483;height:4mm}
.v .no{position:absolute;right:9mm;top:9mm;font-size:8.5pt;font-weight:700;color:#1F2E26;letter-spacing:0.05em}
.v .terms{margin-top:auto;font-size:6.6pt;line-height:1.35;color:#6a7264}
.vs{width:297mm;height:210mm;display:grid;grid-template-columns:148.5mm 148.5mm;grid-template-rows:105mm 105mm;position:relative;page-break-after:always}
.reg{width:297mm;padding:12mm;font-family:'Source Sans 3',sans-serif}
.reg h2{font-family:'Cormorant Garamond',serif;color:#1F2E26;font-size:20pt}
.reg table{width:100%;border-collapse:collapse;margin-top:4mm;font-size:8.5pt}
.reg td,.reg th{border:0.2mm solid #999;padding:1.6mm 2mm;text-align:left}
'''
def voucher(no,amount):
  a=f'<div class="amt">R{amount}</div>' if amount else '<div class="amt open"><div class="row" style="margin:0"><span>Value R</span><i></i></div></div>'
  return f'''<div class="v"><div class="side"><img src="{LOGO}"><div class="t">Briar Café</div></div><div class="fr"></div>
<div class="no">No. EV-{no:04d}</div>
<div class="main"><div class="eb">Gift voucher</div><h2>A treat at Briar Café</h2>{a}
<div class="row"><span>To</span><i></i></div><div class="row"><span>From</span><i></i></div>
<div class="row"><span>Issued</span><i></i><span>Valid until</span><i></i></div>
<div class="terms">Valid for 12 months from the issue date at Briar Café, Evergarde Estate, 36 Main Road, Hogsback. Not exchangeable for cash; no change given. Please hand in this voucher when you pay. Fri to Tue 10am to 4pm · WhatsApp 083 302 7911</div></div></div>'''
vals=[100,200,300,None]; items=[]; n=first
for v in vals:
  for _ in range(per): items.append((n,v)); n+=1
cut='<div style="position:absolute;left:148.5mm;top:0;bottom:0;border-left:0.2mm dashed #999"></div><div style="position:absolute;top:105mm;left:0;right:0;border-top:0.2mm dashed #999"></div>'
pages=''.join('<div class="vs">'+''.join(voucher(*x) for x in items[i:i+4])+cut+'</div>' for i in range(0,len(items),4))
rows=''.join(f'<tr><td>EV-{no:04d}</td><td>{"R"+str(v) if v else "R ____"}</td><td></td><td></td><td></td><td></td><td></td></tr>' for no,v in items)
reg=f'<div class="reg"><h2>Gift voucher register EV-{first:04d} to EV-{n-1:04d}</h2><table><tr><th>No.</th><th>Value</th><th>Sold on</th><th>Bought by</th><th>Valid until</th><th>Redeemed on</th><th>Staff</th></tr>{rows}</table></div>'
import cards
cards.CSS=CSS+VCSS
render(pages,f'Briar gift vouchers EV-{first:04d} to EV-{n-1:04d} A4.pdf','297mm','210mm')
render(reg,f'Briar gift voucher register EV-{first:04d} to EV-{n-1:04d}.pdf','297mm','210mm')
