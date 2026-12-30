import json,re,html
P='coffee-shop.html'
s=open(P,encoding='utf-8').read()
# sections: (name, note, [(item, desc, price_text, offer_price)])
S=[
("Coffee","Espresso, Americano, cappuccino, latte and Briar Rose latte can be hot or iced. Almond milk +R8.",[
 ("Espresso","",[("",30)]),("Cortado","Single espresso cut with an equal amount of warm steamed milk",[("",35)]),
 ("Americano","",[("",35)]),("Cappuccino","",[("",40)]),("Latte","",[("",45)]),
 ("Briar Rose Latte","Our signature: a latte with a delicate hint of rose",[("",55)]),
 ("Bodum plunger coffee","Freshly brewed",[("for one",35),("for two",55)]),
 ("Iced Latte","Espresso, cold milk and ice",[("",50)]),
 ("Iced Briar Rose Latte","Our rose latte over ice with cold milk",[("",60)])]),
("Tea and warm drinks","",[
 ("Ceylon tea","",[("",25)]),("Rooibos","",[("",25)]),("Earl Grey","",[("",28)]),
 ("Hot chocolate","",[("",48)]),("Milo","",[("",48)])]),
("Gourmet milkshakes","",[
 ("Banana & Honey","",[("",70)]),("Peanut Butter","",[("",70)]),("Very Berry","",[("",70)]),("Milo","",[("",70)]),
 ("Iced Coffee","",[("",75)]),("Briar Rose Milkshake","",[("",75)])]),
("Cold drinks","",[
 ("Coca-Cola or Coke Zero (300ml)","",[("",30)]),("Lime cordial & soda","",[("",30)]),("Rose cordial & soda","",[("",35)]),
 ("Fruit juice","Ask for today's selection",[("",35)]),("Appletiser","",[("",38)]),("Still or sparkling water","",[("",25)])]),
("Cakes and bakes","Cakes are served with cream or ice cream.",[
 ("Mini milk tart","Classic custard and cinnamon, each",[("",35)]),
 ("Bran muffin","Carrot and pecans, with cheese and jam or rose jelly",[("",45)]),
 ("Scones","Warm, with cream and homemade local jam or rose jelly",[("",55)]),
 ("Spiced apple & pecan cake","Apple, cinnamon and pecans, served warm",[("",55)]),
 ("Orange cake","Fresh and zesty, with a honeyed cardamom drizzle",[("",68)]),
 ("Chocolate cake (vegan)","Home-baked, rich and moist",[("",68)]),
 ("Barn Goods ice cream","By the tub: salted caramel, peppermint crisp, vanilla, Turkish delight or coffee",[("",48)])]),
("Quiche, soup and salads","",[
 ("Butternut & feta quiche (vegetarian)","An individual quiche of honey-roasted butternut and feta",[("",72)]),
 ("Chicken & mushroom quiche","An individual quiche of tender chicken and mushroom with sweet peppadews, served with a fresh garden side salad",[("",75)]),
 ("Veggie soup (vegan)","Homemade, ask about today's flavour. With white or wholewheat toast",[("",72)]),
 ("Garden salad","Lettuce, tomato, cucumber, carrot, red onion, feta and olives. Vegan without feta. Add grilled chicken +R20",[("",78)]),
 ("The Orchard salad","Brie, apple, toasted pecans, lettuce, carrot, cucumber and tomato",[("",98)])]),
("Paninis","White or wholewheat / Portuguese roll / ciabatta. All served with a small side salad.",[
 ("The Classic (vegetarian)","Cheese and tomato",[("white or wholewheat",50),("Portuguese roll",58),("ciabatta",65)]),
 ("The Head Gardener","Ham, melted cheese and ripe tomato with a touch of Dijon mustard",[("white or wholewheat",75),("Portuguese roll",82),("ciabatta",88)]),
 ("The Potting Shed","Creamy chicken mayo with melted cheese and a sweet chutney, served with a generous side salad",[("white or wholewheat",75),("Portuguese roll",82),("ciabatta",88)]),
 ("The Meadow (vegan)","Our homemade hummus layered with olives, red onion, cucumber and ripe tomato, served with a fresh garden side salad",[("white or wholewheat",75),("Portuguese roll",82),("ciabatta",88)]),
 ("The Firethorn","Grilled chicken, cream cheese and peppadews",[("white or wholewheat",80),("Portuguese roll",88),("ciabatta",92)]),
 ("Bee & Blossom (vegetarian)","Brie, honey and apple",[("white or wholewheat",80),("Portuguese roll",88),("ciabatta",92)]),
 ("The Trellis","Grilled chicken, hummus, cucumber and red onion",[("white or wholewheat",80),("Portuguese roll",88),("ciabatta",92)])]),
("Kids menu","For children under 12.",[
 ("Kids cheese toastie","",[("",35)]),("Kids cheese & tomato toastie","",[("",38)]),
 ("Kids cheese & ham toastie","",[("",42)]),("Kids chicken mayo toastie","",[("",45)]),
 ("Kids milkshake","Very Berry, Banana & Honey, Peanut Butter, Milo or Briar Rose",[("",58)]),
 ("Apple slices with honey","",[("",25)]),("Babyccino","",[("",15)])]),
]
e=html.escape
def price(vs):
  if len(vs)==1 and not vs[0][0]: return f"R{vs[0][1]}"
  if vs[0][0]=="white or wholewheat": return " / ".join(f"R{p}" for _,p in vs)
  return " · ".join(f"{n} R{p}" for n,p in vs)
out=['          <h3 id="menu" style="margin-top:2rem;">Menu</h3>']
for name,note,items in S:
  out.append(f'          <p><strong>{e(name)}</strong>'+(f' <span style="font-size:0.95rem;">({e(note)})</span>' if note else '')+'<br>')
  parts=[]
  for n,d,vs in items:
    parts.append(f'{e(n)} {price(vs)}'+(f' <span style="font-size:0.9rem;opacity:0.8;">({e(d)})</span>' if d else ''))
  out[-1]+='<br>'.join(parts)+'</p>'
out.append('          <p style="font-size:0.95rem;">No alcohol sold: bring your own wine (R40 corkage). Prices may change.</p>')
new='\n'.join(out)
s,n=re.subn(r'          <h3 id="menu".*?<p style="font-size:0.95rem;">Prices may change.</p>',lambda m:new,s,flags=re.S)
assert n==1
# JSON-LD
m=re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)',s,re.S)
ld=json.loads(m.group(2))
secs=[]
for name,note,items in S:
  its=[]
  for n,d,vs in items:
    it={"@type":"MenuItem","name":n}
    if d: it["description"]=d
    offers=[{"@type":"Offer","price":f"{p:.2f}","priceCurrency":"ZAR",**({"name":v} if v else {})} for v,p in vs]
    it["offers"]=offers[0] if len(offers)==1 else offers
    its.append(it)
  sec={"@type":"MenuSection","name":name,"hasMenuItem":its}
  if note: sec["description"]=note
  secs.append(sec)
ld["hasMenu"]={"@type":"Menu","name":"Briar Café menu","url":"https://evergarde.estate/coffee-shop.html#menu","hasMenuSection":secs}
ld["priceRange"]="R15 to R98"
ld["servesCuisine"]=["Coffee","Cafe","Cakes","Light lunches","Salads","Vegetarian","Vegan options"]
ld["description"]="Garden café at Evergarde Estate in Hogsback: coffee, our Briar Rose latte, milkshakes, home-baked cakes and scones, quiches, soup, salads and paninis in a light-filled garden room overlooking old roses and big trees. Kids menu."
s=s[:m.start(2)]+"\n"+json.dumps(ld,ensure_ascii=False,indent=1)+"\n  "+s[m.end(2):]
s=s.replace('content="Briar Café, the garden café at Evergarde Estate, 36 Main Road, Hogsback. Coffee, cakes, quiches and paninis','content="Briar Café, the garden café at Evergarde Estate, 36 Main Road, Hogsback. Coffee, Briar Rose latte, cakes, scones, quiches, soup, salads, paninis and a kids menu')
open(P,'w',encoding='utf-8').write(s)
