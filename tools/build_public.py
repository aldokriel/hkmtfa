#!/usr/bin/env python3
"""Build the public hkmtfa.com index.html from the private tracker page.

Usage: python3 tools/build_public.py <private_index.html> [out=index.html]
- removes the owner's personal statuses (every visitor starts blank; picks stay in their browser)
- removes personal-only races
- adds link-preview tags, canonical URL, Google Analytics (gtag.js) with a consent banner and usage events
- refuses to write if the owner's first name appears anywhere
"""
import re, sys

GA_ID = "G-RC5HCKHFTP"   # Google Analytics 4 measurement ID (loaded directly with gtag.js)
SITE = "https://hkmtfa.com/"
BLOCKED = "al" + "do"      # owner's first name must never appear on the public page

src = open(sys.argv[1], encoding="utf-8").read()
out = sys.argv[2] if len(sys.argv) > 2 else "index.html"
s = src

s, n = re.subn(r'<script id="state" type="application/json">.*?</script>',
               '<script id="state" type="application/json">{}</script>', s, count=1, flags=re.S)
assert n == 1, "state script not found"
s = re.sub(r'\n {id:"hsbc-sportsday-2026",[^\n]*', '', s)
s = s.replace('Others = anything else added by hand (e.g. HSBC Sports Day).', 'Others = other open / masters meets.', 1)
s = re.sub(r'<p class="foot">List updated ([^.]*)\. ', r'<p class="foot">List updated \1. Your picks are saved in this browser only. ', s, count=1)
lines = s.split('\n'); lines[1] = re.sub(r'<html[^>]*>', '<html lang="en">', lines[1]); s = '\n'.join(lines)

# disclaimer wording once analytics is on
s = s.replace('<div class="disclaimer" data-i18n="disc">', '<div class="disclaimer" data-i18n="disc_ga">', 1)
s = s.replace("<b>Disclaimer:</b> This site does not store your data. Any races you mark stay only in your own browser on your own device; nothing is sent to us.",
              "<b>Disclaimer:</b> We don't collect any personal data. Any races you mark stay only in your own browser on your own device. If you accept cookies, anonymous usage statistics are collected with Google Analytics.", 1)

head = f'''<meta property="og:title" content="HONG KONG Track &amp; Field">
<meta property="og:description" content="Promoting masters athletics in Hong Kong. A planner and collection of masters track and field meets in Hong Kong, mainland China and around the world. Not an entry system.">
<meta property="og:image" content="{SITE}og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="HONG KONG MASTERS Track &amp; Field – athletics &amp; sprint meets calendar">
<meta property="og:url" content="{SITE}">
<link rel="canonical" href="{SITE}">
<script>
window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
var __c=null;try{{__c=localStorage.getItem("hkmtfa_consent");}}catch(e){{}}
gtag("consent","default",{{analytics_storage:__c==="granted"?"granted":"denied",ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied"}});
gtag("js",new Date());gtag("config","{GA_ID}");
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
'''
s = s.replace('<link rel="icon" href="favicon.ico"', head + '<link rel="icon" href="favicon.ico"', 1)

banner = '''<div id="cookieBar" style="display:none;position:fixed;left:12px;right:12px;bottom:12px;z-index:60;max-width:720px;margin:0 auto;background:#16181d;color:#fff;border-radius:12px;padding:12px 14px;font-size:13px;line-height:1.45;box-shadow:0 6px 24px rgba(0,0,0,.25)">
  <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap">
    <div style="flex:1;min-width:220px" data-i18n="ck_text">We use cookies for anonymous usage statistics (Google Analytics) to see how the page is used. No personal data is collected. <a href=\"privacy.html\" style=\"color:#fca5a5\">Privacy policy</a></div>
    <button id="ckNo" data-i18n="ck_no" style="font:inherit;font-weight:600;background:transparent;color:#fff;border:1px solid #6b7280;border-radius:8px;padding:6px 12px;cursor:pointer">Decline</button>
    <button id="ckYes" data-i18n="ck_yes" style="font:inherit;font-weight:600;background:#c8102e;color:#fff;border:0;border-radius:8px;padding:7px 14px;cursor:pointer">Accept</button>
  </div>
</div>
<script>
(function(){
  var bar=document.getElementById("cookieBar"), c=null;
  try{c=localStorage.getItem("hkmtfa_consent");}catch(e){}
  if(!c) bar.style.display="block";
  function set(v){try{localStorage.setItem("hkmtfa_consent",v);}catch(e){} gtag("consent","update",{analytics_storage:v}); bar.style.display="none";}
  document.getElementById("ckYes").onclick=function(){set("granted");};
  document.getElementById("ckNo").onclick=function(){set("denied");};
  // usage events (no personal data)
  function ev(n,p){try{gtag("event",n,p||{});}catch(e){}}
  document.addEventListener("click",function(e){
    var b=e.target.closest(".st button"); if(b){ev("race_status",{race_id:b.dataset.id,status:b.dataset.s});return;}
    var a=e.target.closest("a.rlink"); if(a){ev("race_link",{race:(a.textContent||"").replace(" ↗","").trim().slice(0,80),link_url:a.href});return;}
    var k=e.target.closest("a.cal"); if(k){ev("add_to_calendar");return;}
    if(e.target.closest("#copySched")){ev("copy_schedule");return;}
    var g=e.target.closest("#series button"); if(g){ev("series_filter",{series:g.dataset.g});return;}
    var t=e.target.closest("[data-tl]"); if(t){ev("timeline_nav",{step:t.dataset.tl});return;}
  },true);
  if(window.applyStatic) applyStatic();
  var q=document.getElementById("q"),tm; if(q) q.addEventListener("input",function(){clearTimeout(tm);tm=setTimeout(function(){if(q.value.trim().length>1) ev("search",{search_term:q.value.trim().slice(0,60)});},1200);});
})();
</script>
'''
s = s.replace('</body>', banner + '</body>', 1)
# footer link to the privacy policy
s = s.replace('<p class="foot">List updated', '<p class="foot"><a href="privacy.html" style="color:inherit">Privacy policy</a> · List updated', 1)

# ---------- SEO ----------
import json, datetime
TODAY = datetime.date.today().isoformat()
TITLE = "HONG KONG MASTERS Track &amp; Field – Masters Athletics &amp; Sprint Meets Calendar | HKMTFA"
DESC = ("HKMTFA: free calendar of masters athletics and sprint meets for Hong Kong athletes aged 35+ – "
        "60m, 100m, 200m, 400m and more. HKAAA, LCSD, WSE China, Asia Masters, WMA, BMAF and World Masters Games. "
        "香港長青田徑及短跑賽事日曆。")
s = re.sub(r'<title>[^<]*</title>', '<title>' + TITLE + '</title>', s, count=1)
s, n = re.subn(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + DESC + '">', s, count=1)
assert n == 1, "meta description not found"
s = s.replace('document.title = ZHMODE()? "香港田徑" : ttl.dataset.en;',
              'document.title = ZHMODE()? "香港田徑 – 香港長青田徑及短跑賽事日曆 | HKMTFA" : ttl.dataset.en;', 1)
s = s.replace('<meta property="og:title" content="HONG KONG Track &amp; Field">',
              '<meta property="og:title" content="HONG KONG MASTERS Track &amp; Field – Masters Athletics &amp; Sprint Calendar">\n'
              '<meta property="og:site_name" content="HKMTFA – HONG KONG MASTERS Track &amp; Field">\n'
              '<meta property="og:type" content="website">\n<meta property="og:locale" content="en_HK">\n'
              '<meta property="og:locale:alternate" content="zh_HK">\n<meta name="twitter:card" content="summary_large_image">\n'
              '<meta name="keywords" content="Hong Kong masters athletics, Hong Kong masters sprinting, masters track and field Hong Kong, masters sprint meets, HKAAA masters, Asia Masters Athletics, World Masters Athletics, 香港長青田徑, 長青短跑, 香港田徑">', 1)
s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + DESC + '">', s, count=1)

# structured data: organisation, website and upcoming meets
ends = dict(re.findall(r'"([\w-]+)":"(\d{4}-\d{2}-\d{2})"', re.search(r'const ENDS = \{(.*?)\};', s, re.S).group(1)))
links = dict(re.findall(r'"([\w-]+)":"(https?://[^"]+)"', re.search(r'const LINKS = \{(.*?)\};', s, re.S).group(1)))
ORGS = {"wse": {"name": "WSE Athletics Open", "url": "https://www.wse.run"},
        "lcsd": {"name": "Leisure and Cultural Services Department (LCSD)", "url": "https://www.lcsd.gov.hk"},
        "hkaaa": {"name": "Hong Kong, China Association of Athletics Affiliates (HKAAA)", "url": "https://hkaaa.com"},
        "wma": {"name": "World Masters Athletics", "url": "https://world-masters-athletics.org"},
        "tw": {"name": "Chinese Taipei Masters Athletics Association", "url": "https://www.facebook.com/share/1dB714wmik/"}}
ORG_BY_ID = {"mafi-nationals-2027": {"name": "Masters Athletics Federation of India (MAFI)", "url": "https://hkmtfa.com/"}, "amac-2027": {"name": "Masters Athletics Federation of India, for Asia Masters Athletics (AMA)", "url": "https://mmaa.org.my/pdf/2027/24th-amac-1st-circular.pdf"}}
shorts = dict(re.findall(r'"([\w-]+)":\["[^"]*","([^"]*)"\]', re.search(r'const SHORT = \{(.*?)\};', s, re.S).group(1)))
def field_short(rid): return shorts.get(rid)
dls = {}
def field(line, k):
    m = re.search(r'\b' + k + r':"((?:[^"\\]|\\.)*)"', line); return m.group(1) if m else None
events = []
for line in re.findall(r'^ \{id:"[^\n]*', s, re.M):
    rid, g, d, nme, v = (field(line, k) for k in ("id", "g", "d", "n", "v"))
    if field(line, "dl"): dls[rid] = field(line, "dl")
    if not rid or not d or field(line, "tbd") or ends.get(rid, d) < TODAY: continue
    if g == "wse": name, loc = "WSE Athletics Open – " + nme, (v or nme) + ", China"
    elif g == "lcsd": name, loc = nme + " District Age Group Athletic Meet (LCSD)", nme + ", Hong Kong"
    else: name, loc = nme, v or nme
    ev = {"@type": "SportsEvent", "name": name, "sport": "Athletics", "startDate": d, "endDate": ends.get(rid, d),
          "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
          "location": {"@type": "Place", "name": loc, "address": loc}}
    if links.get(rid): ev["url"] = links[rid]
    # optional fields Google asks for (organizer, image, description, offers, performer)
    org = ORG_BY_ID.get(rid) or ORGS.get(g) or {"name": (field_short(rid) or nme), "url": links.get(rid) or SITE}
    ev["organizer"] = {"@type": "Organization", **org}
    ev["image"] = [SITE + "event-1x1.png", SITE + "event-4x3.png", SITE + "event-16x9.png"]
    ev["description"] = (f"{name}: track & field meet in {loc}, {d}" + (f" to {ends[rid]}" if rid in ends else "") +
                         ". Open to masters athletes. Listed on HKMTFA, the Hong Kong masters athletics and sprint meets calendar.")
    ev["offers"] = {"@type": "Offer", "url": links.get(rid) or org.get("url") or SITE, "availability": "https://schema.org/InStock",
                    "category": "Entry", "validThrough": (dls.get(rid) or d)}
    ev["performer"] = {"@type": "PerformingGroup", "name": "Masters athletes (age 35+)"}
    events.append(ev)
events.sort(key=lambda e: e["startDate"])
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": SITE + "#org", "name": "HKMTFA – HONG KONG MASTERS Track & Field", "alternateName": ["HKMTFA", "HONG KONG Track & Field", "Hong Kong Masters Track and Field", "香港田徑"],
     "url": SITE, "email": "info@hkmtfa.com", "logo": SITE + "apple-touch-icon.png",
     "description": "Promoting masters athletics and masters sprinting in Hong Kong."},
    {"@type": "WebSite", "@id": SITE + "#site", "name": "HONG KONG MASTERS Track & Field", "alternateName": ["HKMTFA", "Hong Kong Masters Track and Field"], "url": SITE,
     "inLanguage": ["en", "zh-Hant-HK"], "publisher": {"@id": SITE + "#org"}},
    {"@type": "ItemList", "name": "Upcoming masters athletics and sprint meets", "itemListElement":
        [{"@type": "ListItem", "position": i + 1, "item": e} for i, e in enumerate(events)]}]}
s = s.replace('<link rel="canonical"', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + '</script>\n<link rel="canonical"', 1)

# visible, crawlable "about" section (bilingual through the page's own i18n)
about_en = {
 "seo_h": "Masters sprinting &amp; athletics in Hong Kong",
 "seo_p1": "HKMTFA (HONG KONG MASTERS Track &amp; Field) is a free calendar of masters athletics meets for Hong Kong athletes aged 35 and over. It gathers the sprint and track &amp; field competitions that welcome masters athletes – 60m, 100m, 200m, 400m, hurdles, relays, jumps and throws – so you can plan your season in one place.",
 "seo_p2": "Meets include HKAAA (Hong Kong, China Association of Athletics Affiliates) competitions, LCSD District Age Group Athletic Meets, WSE Athletics Open races in mainland China, the Asia Masters Athletics Championships, World Masters Athletics (WMA) and European Masters championships, British Masters (BMAF) meets, South African masters meets and the World Masters Games.",
 "seo_p3": "Mark meets as Entered, Pending or Considering to build your own race schedule and 6-week timeline, add them to Google Calendar, and follow the links to enter with each organiser. Know a masters meet we have missed? Email <a href=\"mailto:info@hkmtfa.com\">info@hkmtfa.com</a>.",
}
about_zh = {
 "seo_h": "香港長青短跑及田徑",
 "seo_p1": "HKMTFA（香港田徑）是一個免費的長青田徑賽事日曆，為35歲或以上的香港運動員而設，集合歡迎長青運動員參加的短跑及田徑比賽——60米、100米、200米、400米、跨欄、接力、跳項及擲項——讓你在同一處規劃整個賽季。",
 "seo_p2": "收錄賽事包括田總（中國香港田徑總會）比賽、康文署分區分齡田徑比賽、中國內地 WSE 田徑公開賽、亞洲長青田徑錦標賽、世界長青田徑（WMA）及歐洲長青錦標賽、英國長青（BMAF）賽事、南非長青賽事及世界長青運動會。",
 "seo_p3": "將賽事標示為已報名、待定或考慮中，即可建立個人賽程及六星期時間表、加入 Google 日曆，並透過連結向各主辦單位報名。發現我們遺漏了長青賽事？請電郵 <a href=\"mailto:info@hkmtfa.com\">info@hkmtfa.com</a>。",
}
section = ('<section class="seo-about" style="margin-top:18px;font-size:13.5px;line-height:1.55;padding-bottom:6px">\n'
           '  <h2 class="sec" data-i18n="seo_h">' + about_en["seo_h"] + '</h2>\n' +
           ''.join('  <p style="margin:10px 16px" data-i18n="%s">%s</p>\n' % (k, about_en[k]) for k in ("seo_p1", "seo_p2", "seo_p3")) + '</section>\n')
s, n = re.subn(r'(\s*<div class="disclaimer")', '\n' + section + r'\1', s, count=1)
assert n == 1, "disclaimer anchor not found"
s, n = re.subn(r'const ZH = \{', 'const ZH = {' + ''.join('%s:%s,' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in about_zh.items()), s, count=1)
assert n == 1, "ZH dictionary not found"

assert '"lcsd-yl":"entered"' not in s, "personal statuses left in page"
assert not re.search(BLOCKED, s, re.I), "blocked name found: " + str(re.findall(r'.{30}' + BLOCKED + r'.{30}', s, re.I)[:3])
assert GA_ID.startswith("G-")
open(out, "w", encoding="utf-8").write(s)
print("wrote", out)

# ---------- Chinese page: /zh/ (same page, starts in Chinese) ----------
import os
ZH_TITLE = "香港田徑 – 香港長青田徑及短跑賽事日曆 | HKMTFA"
ZH_DESC = "HKMTFA：免費的香港長青田徑及短跑賽事日曆，為35歲或以上運動員而設——60米、100米、200米、400米等。收錄田總、康文署、WSE 田徑公開賽、亞洲長青、世界長青田徑（WMA）等賽事，可建立個人賽程及加入 Google 日曆。"
HREFLANG = ('<link rel="alternate" hreflang="en" href="' + SITE + '">\n<link rel="alternate" hreflang="zh-Hant" href="' + SITE + 'zh/">\n'
            '<link rel="alternate" hreflang="x-default" href="' + SITE + '">\n')
s = re.sub(r'(href|src)="(favicon\.ico|apple-touch-icon\.png|privacy\.html)"', r'\1="/\2"', s)
s = s.replace('<link rel="canonical"', HREFLANG + '<link rel="canonical"', 1)
open(out, "w", encoding="utf-8").write(s)
z = s
def zrep(a, b, regex=False):
    global z
    if regex: z, n = re.subn(a, b, z, count=1)
    else: n = z.count(a); z = z.replace(a, b, 1)
    assert n >= 1, "zh: not found " + a[:60]
zrep('<html lang="en">', '<html lang="zh-Hant-HK">')
zrep(r'<title>[^<]*</title>', '<title>' + ZH_TITLE + '</title>', True)
zrep(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + ZH_DESC + '">', True)
zrep(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + ZH_DESC + '">', True)
zrep(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + ZH_TITLE + '">', True)
zrep('<meta property="og:locale" content="en_HK">\n<meta property="og:locale:alternate" content="zh_HK">',
     '<meta property="og:locale" content="zh_HK">\n<meta property="og:locale:alternate" content="en_HK">')
zrep('<meta property="og:url" content="' + SITE + '">', '<meta property="og:url" content="' + SITE + 'zh/">')
zrep('<link rel="canonical" href="' + SITE + '">', '<link rel="canonical" href="' + SITE + 'zh/">')
zrep(r'let LANG = "en";\ntry\{[^\n]*\}catch\(e\)\{\}', 'let LANG = "zh";', True)   # always opens in Chinese
zrep(': ttl.dataset.en; }', ': ' + json.dumps(re.sub("&amp;", "&", TITLE)) + '; }')
assert not re.search(BLOCKED, z, re.I)
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(out)), "zh"), exist_ok=True)
open(os.path.join(os.path.dirname(os.path.abspath(out)), "zh", "index.html"), "w", encoding="utf-8").write(z)
print("wrote zh/index.html")

import os
d = os.path.dirname(os.path.abspath(out))
open(os.path.join(d, "robots.txt"), "w").write("User-agent: *\nAllow: /\nSitemap: " + SITE + "sitemap.xml\n")
open(os.path.join(d, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  '  <url><loc>' + SITE + '</loc><lastmod>' + TODAY + '</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>\n'
  '  <url><loc>' + SITE + 'zh/</loc><lastmod>' + TODAY + '</lastmod><changefreq>weekly</changefreq><priority>0.9</priority></url>\n'
  '  <url><loc>' + SITE + 'privacy.html</loc><changefreq>yearly</changefreq><priority>0.3</priority></url>\n</urlset>\n')
