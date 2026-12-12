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
<meta property="og:image" content="{SITE}apple-touch-icon.png">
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

assert '"lcsd-yl":"entered"' not in s, "personal statuses left in page"
assert not re.search(BLOCKED, s, re.I), "blocked name found: " + str(re.findall(r'.{30}' + BLOCKED + r'.{30}', s, re.I)[:3])
assert GA_ID.startswith("G-")
open(out, "w", encoding="utf-8").write(s)
print("wrote", out)
