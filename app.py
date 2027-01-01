from flask import Flask, render_template, request
import os
import json
import re
from collections import Counter

app = Flask(__name__)

BUSINESS = {
    "name": "InclusiveXComputers",
    "tagline": "Technology For Less.",
    "address": "3066 Trident Way, Waterford, Portmore, Jamaica",
    "phone_display": "+1 (876) 344-5019",
    "phone_link": "18763445019",
    "whatsapp": "18765177807",
    "email": "inclusivexcomputers@gmail.com",
    "website": "https://inclusivexcomputers.onrender.com"
}

# Product names, prices, photos and listing links imported from the supplied Marketplace export.
with open(os.path.join(os.path.dirname(__file__), "data", "products.json"), encoding="utf-8") as f:
    PRODUCTS = json.load(f)

# Main category > (subcategory, words in the product name). Order of MATCH decides ties.
TREE = [
 ("Perfumes", "Fragrances and body sprays.", [
  ("Body Sprays", r"body spray|body mist"),
  ("Perfumes", r"\boz\b|\d(\.\d)?oz|\b(edp|edt|parfum|perfume|cologne|armaf|lattafa|versace)\b|\b\d+ ?ml\b.*(men|women|unisex)|dylan")]),
 ("Car & Sound Systems", "Car audio, speakers and sound equipment.", [
  ("Car Audio", r"car audio|tarafonics|tara ?phonics"),
  ("Sound Systems", r"sound ?system|soundblast|sound blast|subwoofer|sound ?bar|partybox|partylight|amplifier|\bamps?\b|powered|jpxh"),
  ("Speakers & Mics", r"speakers?|\bmic\b|microphone|\buhf\b")]),
 ("Gaming", "Consoles, games and gaming gear.", [
  ("Consoles", r"playstation|\bps[45]\b|nintendo|xbox series"),
  ("Gaming Gear", r"gaming|\bg920\b|controller|racing wheel|joystick|primus")]),
 ("Furniture", "Chairs, desks, beds and more.", [
  ("Chairs", r"chair"), ("Desks", r"\bdesk"),
  ("Beds & Mattresses", r"mattress|\bbed|\bking\b|\bqueen\b|\btwin\b|caribbean comfort|\bcc-"),
  ("Living & Dining", r"furniture|couch|coutch|sofa|dress[eo]r|dining|table|mirror|recliner")]),
 ("Printers & Supplies", "Printers, ink and office equipment.", [
  ("Ink & Toner", r"\bink\b|toner|cartridge|drum kit|- (black|cyan|magenta|yellow) - original"),
  ("Printers & Scanners", r"printer|scanner|scanjet|laserjet|deskjet|ecotank|laminator|shredder")]),
 ("Computer Parts & Storage", "Memory, drives, processors and boards.", [
  ("Memory (RAM)", r"\bddr[345]|sodimm|dimm\b|memory module"),
  ("Drives & USB", r"\bssd\b|\bhdd\b|hard drive|flash drive|microsd|\bsd card|\blto\b|datatraveler"),
  ("Processors & Boards", r"core i[3579]|ryzen|motherboard|processor|graphics card|power supply|cooler master")]),
 ("Networking & Security", "Routers, cables, cameras and network tools.", [
  ("Cameras & Access Control", r"camera|surveillance|prox card|zk ?teco|\bnvr\b|\bdvr\b|doorbell"),
  ("Routers & Wi-Fi", r"router|wi-?fi (system|range)|range extender|\bdeco\b|access point|wireless bridge|\bswitch\b|unifi|ubiquiti|omada|mercusys|tp-?link"),
  ("Network Cables & Tools", r"patch cord|cat ?[56]|keystone|modular|nexxt|crimp|punch|duplex|fiber|\blc\b|rack")]),
 ("Accessories", "Computer and mobile accessories.", [
  ("Keyboards & Mice", r"keyboard|keypad|mouse|mice"),
  ("Headphones", r"headset|headphones?|earphones?|earbuds?|airpods"),
  ("Chargers, Power & Cables", r"charger|power bank|adapt[eo]r|\bcable\b|\busb\b|hdmi|3\.5mm|surge|power.?strip|\bups\b|battery|\bhub\b|dock"),
  ("Bags, Cases & Stands", r"\b(bag|backpack|case|cover|sleeve|mount|mounting|bracket|stand|protector|screen)\b"),
  ("Other Accessories", r"webcam|remote|klip xtreme|belkin")]),
 ("Phones & Tablets", "Smartphones and tablets.", [
  ("Tablets", r"ipad|tablet|\btab\b|tmax"),
  ("iPhones", r"iphone|\d\d pro max"),
  ("Samsung Phones", r"samsung (galaxy )?[sazm]\d\d|galaxy"),
  ("Other Phones", r"phone|infinix|\bzte\b|redmi|alcatel|idect|\b(64|128|256|512) ?gb\b")]),
 ("Laptops & Computers", "Computers for school, work and business.", [
  ("Laptops", r"laptop|notebook|chromebook|macbook"),
  ("Desktops & Monitors", r"desktop|monitor|computer|all.in.one")]),
 ("Smart TVs", "Entertainment and home viewing.", [
  ("TVs", r"\btv\b|television|\d\d\"\W{0,3}smart"),
  ("Projectors & Screens", r"projector|projection")]),
 ("Appliances", "Appliances for your home or business.", [
  ("Freezers", r"freezer|fz"),
  ("Coolers & Showcases", r"cooler|sho(w)?case|bottle|showcase"),
  ("Fridges", r"fridge|refrigerator|imp.*fr|\brf\d\d|\bsbs\b"),
  ("Washers & Dryers", r"wash|\btub\b|dryer"),
  ("Air Conditioners & Fans", r"\ba\W?c\b|a/c|\bbtu\b|air condition|\bfan\b|lasko|eas41"),
  ("Stoves & Ovens", r"stove|\brange\b|oven|cooktop|burner|broiler|ne63"),
  ("Microwaves", r"microwave|\bnn\b|\bnn\d"),
  ("Air Fryers & Grills", r"fr[yi]er|grill|toast"),
  ("Blenders & Mixers", r"blender|mixer|juicer|\bbl\d|\bhb\W"),
  ("Water Dispensers", r"water disp"),
  ("Other Appliances", r"kettle|coffee|\bcm-|iron|\bir\d|popcorn|warmer|cooker|black & decker|black and decker|hamilton|brentwood|frigidaire|blaupunkt|panasonic|imperial|blackpoint|\bbp\d|imp\d|hisense")]),
]
# Specific groups are checked before broad ones.
MATCH = ["Perfumes", "Printers & Supplies", "Computer Parts & Storage", "Furniture", "Car & Sound Systems", "Gaming",
         "Networking & Security", "Accessories", "Smart TVs", "Laptops & Computers", "Phones & Tablets", "Appliances"]
RULES = [(c, s, r) for m in MATCH for c, _, subs in TREE if c == m for s, r in subs]
for p in PRODUCTS:
    p["category"], p["sub"] = next(((c, s) for c, s, r in RULES if re.search(r, p["name"], re.I)), ("More", "Other Items"))
COUNTS = Counter((p["category"], p["sub"]) for p in PRODUCTS)
TREE.append(("More", "Everything else in the shop.", [("Other Items", "")]))
SHOP = [(c, d, [(s, COUNTS[c, s]) for s, _ in subs if COUNTS[c, s]]) for c, d, subs in TREE]
SHOP.sort(key=lambda x: ["Phones & Tablets","Laptops & Computers","Smart TVs","Appliances","Accessories","Printers & Supplies"].index(x[0]) if x[0] in ["Phones & Tablets","Laptops & Computers","Smart TVs","Appliances","Accessories","Printers & Supplies"] else (99 if x[0]=="More" else 10))

PER_PAGE = 24

@app.context_processor
def inject_business():
    return {"business": BUSINESS}

@app.route("/")
def home():
    q = request.args.get("q", "").strip()
    cat = request.args.get("cat", "")
    sub = request.args.get("sub", "")
    found = [p for p in PRODUCTS
             if (not cat or p["category"] == cat)
             and (not sub or p["sub"] == sub)
             and q.lower() in (p["name"] + " " + p["category"] + " " + p["sub"]).lower()]
    pages = max(1, -(-len(found) // PER_PAGE))
    page = min(max(request.args.get("page", 1, type=int), 1), pages)
    return render_template("index.html", categories=SHOP, sub=sub, subs=next((x[2] for x in SHOP if x[0] == cat), []),
                           products=found[(page - 1) * PER_PAGE:page * PER_PAGE],
                           found=len(found), page=page, pages=pages, query=q, cat=cat,
                           all_products_count=len(PRODUCTS))

@app.route("/robots.txt")
def robots():
    return app.response_class(
        "User-agent: *\nAllow: /\nSitemap: https://inclusivexcomputers.onrender.com/sitemap.xml\n",
        mimetype="text/plain"
    )

@app.route("/sitemap.xml")
def sitemap():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://inclusivexcomputers.onrender.com/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>
</urlset>"""
    return app.response_class(xml, mimetype="application/xml")

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
