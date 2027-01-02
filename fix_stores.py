# Boost Back: load store rates from GitHub, show 12 featured chips, fix store names with apostrophes,
# and bump the app version for the store update.
import os, re
home = os.path.expanduser("~/tally-native")
p = home + "/www/index.html"
h = open(p, encoding="utf-8").read()
if "RATES_URL" in h:
    print("Store update already in. OK")
else:
    swaps = [
      ("let storeNames = Object.keys(DATA);",
       "let storeNames = Object.keys(DATA);\nconst RATES_URL = 'https://raw.githubusercontent.com/trustfundxx/boostback-rates/main/rates.json';\nlet FEATURED = [];"),
      ("""    const res = await fetch('rates.json', { cache: 'no-store' });
    if(!res.ok) throw new Error('rates.json not found');
    const json = await res.json();
    PROGRAMS = json.programs;
    DATA = json.stores;
    storeNames = Object.keys(DATA);""",
       """    let json = null;
    try {
      const r = await fetch(RATES_URL, { cache: 'no-store' });
      if(r.ok) json = await r.json();
    } catch(e){}
    if(!json){
      const res = await fetch('rates.json', { cache: 'no-store' });
      if(!res.ok) throw new Error('rates.json not found');
      json = await res.json();
    }
    PROGRAMS = json.programs;
    DATA = json.stores;
    storeNames = Object.keys(DATA);
    FEATURED = (json.featured || []).filter(s => DATA[s]);"""),
      ("""  document.getElementById('chips').innerHTML = storeNames.map(s =>
    `<button onclick="selectStore('${s}')">${s}</button>`).join('');""",
       """  const list = FEATURED.length ? FEATURED : storeNames.slice(0, 12);
  document.getElementById('chips').innerHTML = list.map(s =>
    `<button onclick="selectStore(storeNames[${storeNames.indexOf(s)}])">${s}</button>`).join('');"""),
      ("""box.innerHTML = matches.map(s => `<button onclick="selectStore('${s}')">${s}</button>`).join('');""",
       """box.innerHTML = matches.map(s => `<button onclick="selectStore(storeNames[${storeNames.indexOf(s)}])">${s}</button>`).join('');"""),
    ]
    missing = [a[:50] for a, b in swaps if h.count(a) != 1]
    if missing:
        print("Could not find the spot. Nothing changed.", missing)
        raise SystemExit(1)
    open(p + ".bak4", "w", encoding="utf-8").write(h)
    for a, b in swaps:
        h = h.replace(a, b, 1)
    open(p, "w", encoding="utf-8").write(h)
    print("Store update added. OK")
    bump = True

if "bump" in dir():
    x = home + "/ios/App/App.xcodeproj/project.pbxproj"
    t = open(x).read()
    t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
    t = t.replace("MARKETING_VERSION = 1.0;", "MARKETING_VERSION = 1.1;")
    open(x, "w").write(t)
    print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
    g = home + "/android/app/build.gradle"
    t = open(g).read()
    t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
    t = t.replace('versionName "1.0"', 'versionName "1.1"')
    open(g, "w").write(t)
    print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# search that ignores apostrophes, accents and spaces (kiehls -> Kiehl's, estee -> Estée)
h = open(p, encoding="utf-8").read()
if "function norm(" in h:
    print("Search update already in. OK")
else:
    sw = [
      ("const RATES_URL", "function norm(s){ return String(s).normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,''); }\nconst RATES_URL"),
      ("const matches = storeNames.filter(s => s.toLowerCase().includes(q));",
       "const nq = norm(q);\n  const matches = nq ? storeNames.filter(s => norm(s).includes(nq)) : [];"),
      ("""  const match = storeNames.find(s => s.toLowerCase() === q.toLowerCase())
    || storeNames.find(s => s.toLowerCase().includes(q.toLowerCase()));""",
       """  const nq = norm(q);
  const match = storeNames.find(s => norm(s) === nq)
    || (nq ? storeNames.find(s => norm(s).includes(nq)) : null);"""),
    ]
    bad = [a[:40] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Search update: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Search update added. OK")

# show the date the rates were last refreshed
h = open(p, encoding="utf-8").read()
if "updated ' +" in h:
    print("Date update already in. OK")
else:
    a = """    const ageHrs = (Date.now() - new Date(json.generated_at)) / 3600000;
    document.getElementById('freshness').textContent = 'Estimated rates';"""
    b = """    const upd = new Date(json.generated_at);
    document.getElementById('freshness').textContent = isNaN(upd) ? 'Estimated rates' : 'Estimated rates · updated ' + upd.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });"""
    if h.count(a) == 1:
        open(p, "w", encoding="utf-8").write(h.replace(a, b, 1))
        print("Date update added. OK")
    else:
        print("Date update: could not find the spot. Nothing changed.")

# wording: "Today's posted rates · updated <date>" (label can be changed later from rates.json), clearer disclaimer
h = open(p, encoding="utf-8").read()
if "json.label" in h:
    print("Wording update already in. OK")
else:
    sw = [
      ("""document.getElementById('freshness').textContent = isNaN(upd) ? 'Estimated rates' : 'Estimated rates · updated ' + upd.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });""",
       """const lbl = json.label || "Today's posted rates";
    document.getElementById('freshness').textContent = isNaN(upd) ? lbl : lbl + ' · updated ' + upd.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });"""),
      ("""    document.getElementById('freshness').textContent = 'Estimated rates';""",
       """    document.getElementById('freshness').textContent = 'Posted rates';"""),
      ("""Rates are estimates, not live, and can change daily. Confirm the rate on the program's own site before you buy.""",
       """Rates are checked every morning from what each program posts and can change during the day. Confirm the rate on the program's own site before you buy."""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Wording update: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Wording update added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        t = t.replace("MARKETING_VERSION = 1.1;", "MARKETING_VERSION = 1.2;")
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        t = t.replace('versionName "1.1"', 'versionName "1.2"')
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# 1.3: a button on every program that opens that store's page in that program (links come from rates.json)
h = open(p, encoding="utf-8").read()
if "function linkFor(" in h:
    print("Link buttons already in. OK")
else:
    sw = [
      ("""  .winner-note{margin-top:14px; font-size:12.5px; line-height:1.5; color:var(--paper-dim);}""",
       """  .winner-note{margin-top:14px; font-size:12.5px; line-height:1.5; color:var(--paper-dim);}
  .go-btn{display:block; margin-top:16px; background:var(--gold); color:var(--ink); text-align:center;
    padding:12px 14px; font-size:15px; font-weight:600; text-decoration:none; border-radius:3px;}
  .go-link{display:inline-block; margin-top:4px; font-size:12.5px; color:var(--gold-deep);
    font-weight:600; text-decoration:none;}"""),
      ("""        <p class="winner-note" id="winnerNote"></p>""",
       """        <p class="winner-note" id="winnerNote"></p>
        <a class="go-btn" id="winnerGo" href="#" style="display:none;"></a>"""),
      ("""async function loadRates(){""",
       """let DOMAINS = {};
function linkFor(store, id){
  const e = (DATA[store] || {})[id] || {};
  const p = PROGRAMS[id] || {};
  if(e.url) return e.url;
  const dm = DOMAINS[store];
  if(p.storeUrl && (dm || p.storeUrl.indexOf('{domain}') < 0))
    return p.storeUrl.replace('{domain}', dm || '').replace('{q}', encodeURIComponent(store));
  return p.home || '';
}
async function loadRates(){"""),
      ("""    DATA = json.stores;\n""",
       """    DATA = json.stores;\n    DOMAINS = json.domains || {};\n"""),
      ("""  document.getElementById('winnerNote').textContent = winner.note || '';""",
       """  document.getElementById('winnerNote').textContent = winner.note || '';
  const wGo = document.getElementById('winnerGo');
  const wUrl = linkFor(currentStore, winner.id);
  wGo.href = wUrl || '#';
  wGo.textContent = 'Go to ' + winner.name + ' ›';
  wGo.style.display = wUrl ? 'block' : 'none';"""),
      ("""          ${r.note ? `<div class="note">${r.note}</div>` : ''}
        </div>""",
       """          ${r.note ? `<div class="note">${r.note}</div>` : ''}
          ${linkFor(currentStore, r.id) ? `<a class="go-link" href="${linkFor(currentStore, r.id)}">Go to ${r.name} ›</a>` : ''}
        </div>"""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Link buttons: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Link buttons added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        t = t.replace("MARKETING_VERSION = 1.2;", "MARKETING_VERSION = 1.3;")
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        t = t.replace('versionName "1.2"', 'versionName "1.3"')
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# 1.3 (part 2): real coupon codes and "New to X? Sign up" links, both read from rates.json
h = open(p, encoding="utf-8").read()
if "json.coupons" in h:
    print("Coupons + sign-up links already in. OK")
else:
    sw = [
      ("""  .coupon-desc{font-size:12.5px; color:#5a5648; margin:8px 0 0;}""",
       """  .coupon-desc{font-size:12.5px; color:#5a5648; margin:8px 0 0;}
  .coupon-item{padding:10px 0; border-top:1px dashed var(--line);}
  .coupon-item:first-of-type{border-top:none; padding-top:2px;}
  .coupon-exp{font-size:11px; color:#a39d8c; margin-top:3px;}
  .join-link{display:inline-block; margin-top:3px; font-size:12px; color:#5a5648; text-decoration:underline;}
  .winner-card .join-link{display:block; text-align:center; margin-top:10px; color:var(--paper-dim);}"""),
      ("""        <a class="go-btn" id="winnerGo" href="#" style="display:none;"></a>""",
       """        <a class="go-btn" id="winnerGo" href="#" style="display:none;"></a>
        <a class="join-link" id="winnerJoin" href="#" style="display:none;"></a>"""),
      ("""let DOMAINS = {};""",
       """let DOMAINS = {};
let LIVE_COUPONS = {};
function esc(s){ return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function joinFor(id){ const s = (PROGRAMS[id] || {}).signup; return s && s.url ? s : null; }
function copyCode(btn, code){
  try { if(navigator.clipboard) navigator.clipboard.writeText(code).catch(function(){}); } catch(e){}
  btn.textContent = 'COPIED';
  setTimeout(function(){ btn.textContent = 'COPY'; }, 1200);
}"""),
      ("""    DOMAINS = json.domains || {};\n""",
       """    DOMAINS = json.domains || {};\n    LIVE_COUPONS = json.coupons || {};\n"""),
      ("""  wGo.style.display = wUrl ? 'block' : 'none';""",
       """  wGo.style.display = wUrl ? 'block' : 'none';
  const wJoin = document.getElementById('winnerJoin');
  const wj = joinFor(winner.id);
  wJoin.href = wj ? wj.url : '#';
  wJoin.textContent = wj ? (wj.label || ('New to ' + winner.name + '? Sign up here ›')) : '';
  wJoin.style.display = wj ? 'block' : 'none';"""),
      ("""          ${linkFor(currentStore, r.id) ? `<a class="go-link" href="${linkFor(currentStore, r.id)}">Go to ${r.name} ›</a>` : ''}""",
       """          ${linkFor(currentStore, r.id) ? `<a class="go-link" href="${linkFor(currentStore, r.id)}">Go to ${r.name} ›</a>` : ''}
          ${joinFor(r.id) ? `<br><a class="join-link" href="${esc(joinFor(r.id).url)}">${esc(joinFor(r.id).label || ('New to ' + r.name + '? Sign up here ›'))}</a>` : ''}"""),
      ("""  const coupon = SHOW_DEALS ? COUPONS[currentStore] : null;
  const couponCard = document.getElementById('couponCard');
  if(coupon){
    document.getElementById('couponCode').textContent = coupon.code;
    document.getElementById('couponDesc').textContent = coupon.desc;
    couponCard.style.display = 'block';
  } else {
    couponCard.style.display = 'none';
  }""",
       """  const codes = (LIVE_COUPONS[currentStore] || []).filter(c => c && c.code).slice(0, 3);
  const couponCard = document.getElementById('couponCard');
  if(codes.length){
    couponCard.innerHTML = `<div class="coupon-label">COUPON CODES</div>` + codes.map(c => {
      const code = String(c.code).replace(/[^A-Za-z0-9_-]/g, '');
      return `<div class="coupon-item">
        <div class="coupon-row">
          <div class="coupon-code">${code}</div>
          <button class="coupon-copy" onclick="copyCode(this,'${code}')">COPY</button>
        </div>
        ${c.desc ? `<p class="coupon-desc">${esc(c.desc)}</p>` : ''}
        ${c.exp ? `<div class="coupon-exp">${esc(c.exp)}</div>` : ''}
      </div>`;
    }).join('') + `<p class="coupon-exp" style="margin-top:8px;">Codes found this morning. Some only work on certain items or for store members.</p>`;
    couponCard.style.display = 'block';
  } else {
    couponCard.style.display = 'none';
  }"""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Coupons + sign-up links: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Coupons + sign-up links added. OK")

# 1.3 (part 3): partner deal card (e.g. Hooga Health) read from rates.json "partners"
h = open(p, encoding="utf-8").read()
if "partnerBox" in h:
    print("Partner deals already in. OK")
else:
    sw = [
      ("""  .coupon-exp{font-size:11px; color:#a39d8c; margin-top:3px;}""",
       """  .coupon-exp{font-size:11px; color:#a39d8c; margin-top:3px;}
  .partner-card{border-style:solid; border-color:var(--gold); margin-bottom:6px;}
  .partner-name{font-family:var(--font-display); font-size:19px; color:var(--ink); margin:2px 0 4px;}
  .partner-card .go-btn{margin-top:12px;}"""),
      ("""    <div class="empty-state" id="notCovered" style="display:none;">""",
       """    <div id="partnerBox"></div>

    <div class="empty-state" id="notCovered" style="display:none;">"""),
      ("""    LIVE_COUPONS = json.coupons || {};\n""",
       """    LIVE_COUPONS = json.coupons || {};\n    PARTNERS = (json.partners || []).filter(x => x && x.name && x.url);\n    renderPartners();\n"""),
      ("""let LIVE_COUPONS = {};""",
       """let LIVE_COUPONS = {};
let PARTNERS = [];
function renderPartners(){
  const box = document.getElementById('partnerBox');
  if(!box) return;
  box.innerHTML = PARTNERS.map(x => {
    const code = x.code ? String(x.code).replace(/[^A-Za-z0-9_-]/g, '') : '';
    return `<div class="coupon-card partner-card">
      <div class="coupon-label">${esc(x.label || 'PARTNER DEAL')}</div>
      <div class="partner-name">${esc(x.name)}</div>
      ${x.desc ? `<p class="coupon-desc" style="margin-top:0;">${esc(x.desc)}</p>` : ''}
      ${code ? `<div class="coupon-row" style="margin-top:10px;"><div class="coupon-code">${code}</div><button class="coupon-copy" onclick="copyCode(this,'${code}')">COPY</button></div>` : ''}
      <a class="go-btn" href="${esc(x.url)}">${esc(x.button || ('Shop ' + x.name + ' ›'))}</a>
      <div class="coupon-exp" style="margin-top:8px;">Boost Back may earn a commission from this partner.</div>
    </div>`;
  }).join('');
}"""),
      ("""  if(match){ selectStore(match); return; }
  showNotCovered(q);""",
       """  if(match){ selectStore(match); return; }
  const pm = PARTNERS.find(x => norm(x.name).includes(nq) || nq.includes(norm(x.name)));
  if(pm){
    currentStore = null;
    document.getElementById('suggestions').classList.remove('open');
    document.getElementById('result').style.display = 'none';
    document.getElementById('notCovered').style.display = 'none';
    document.getElementById('emptyState').style.display = 'none';
    input.blur();
    document.getElementById('partnerBox').scrollIntoView({behavior:'smooth', block:'center'});
    return;
  }
  showNotCovered(q);"""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Partner deals: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Partner deals added. OK")

# 1.4: search by product -> cheapest price after cashback at Walmart, Target, Amazon, Ulta, CVS, Walgreens
h = open(p, encoding="utf-8").read()
if "PRICES_URL" in h:
    print("Product search already in. OK")
else:
    sw = [
      ("""  .suggestions{""",
       """  .mode-toggle{display:flex; gap:6px; margin-bottom:8px;}
  .mode-toggle button{flex:1; padding:8px 0; font-size:13px; letter-spacing:0.3px; font-family:var(--font-body);
    background:transparent; border:1.5px solid var(--ink); color:var(--ink); border-radius:2px; cursor:pointer;}
  .mode-toggle button.on{background:var(--ink); color:var(--paper);}
  .price-row{display:flex; justify-content:space-between; align-items:flex-start; gap:10px; padding:13px 0; border-bottom:1px solid var(--line);}
  .price-row .t{font-size:12px; color:#8a8577; margin-top:2px;}
  .price-row .v{font-family:var(--font-mono); font-size:15px; color:var(--sage); white-space:nowrap; text-align:right;}
  .price-row .v small{display:block; font-size:11px; color:#a39d8c; font-family:var(--font-body);}
  .suggestions{"""),
      ("""    <div class="search-wrap">
      <div class="search-box">""",
       """    <div class="search-wrap">
      <div class="mode-toggle">
        <button id="modeStores" class="on" onclick="setMode('stores')">Stores</button>
        <button id="modeProducts" onclick="setMode('products')">Products</button>
      </div>
      <div class="search-box">"""),
      ("""    <div id="result" style="display:none;">""",
       """    <div id="productResult" style="display:none;"></div>

    <div id="result" style="display:none;">"""),
      ("""const input = document.getElementById('storeInput');
input.addEventListener('input', () => {
""",
       """const input = document.getElementById('storeInput');
input.addEventListener('input', () => {
  if(searchMode === 'products') return;
"""),
      ("""function handleSearch(){
  const q = input.value.trim();
  if(!q) return;""",
       """const PRICES_URL = 'https://boostback-prices.boostback.workers.dev/';
let searchMode = 'stores';
const STORE_SEARCH = {
  'Walmart': 'https://www.walmart.com/search?q=', 'Target': 'https://www.target.com/s?searchTerm=',
  'Amazon': 'https://www.amazon.com/s?k=', 'Ulta Beauty': 'https://www.ulta.com/search?search=',
  'CVS': 'https://www.cvs.com/search?searchTerm=', 'Walgreens': 'https://www.walgreens.com/search/results.jsp?Ntt=',
  'Sephora': 'https://www.sephora.com/search?keyword=', "Macy's": 'https://www.macys.com/shop/search?keyword=',
  'Nordstrom': 'https://www.nordstrom.com/sr?keyword=', 'Nordstrom Rack': 'https://www.nordstromrack.com/sr?keyword=',
  "Bloomingdale's": 'https://www.bloomingdales.com/shop/search?keyword='
};
function setMode(m){
  searchMode = m;
  document.getElementById('modeStores').classList.toggle('on', m === 'stores');
  document.getElementById('modeProducts').classList.toggle('on', m === 'products');
  input.placeholder = m === 'products' ? "What are you buying? (e.g. L'Oreal conditioner)" : 'Where are you shopping?';
  input.value = '';
  document.getElementById('suggestions').classList.remove('open');
  document.getElementById('chips').style.display = m === 'products' ? 'none' : '';
  document.getElementById('result').style.display = 'none';
  document.getElementById('notCovered').style.display = 'none';
  document.getElementById('productResult').style.display = 'none';
  document.getElementById('emptyState').style.display = m === 'products' ? 'none' : 'block';
  currentStore = null;
}
function bestReward(store){
  if(!DATA[store]) return null;
  const rows = buildRows(store).filter(r => !r.locked && r.value > 0).sort((a, b) => b.value - a.value);
  return rows[0] || null;
}
async function productSearch(q){
  if(PAYWALL_ENABLED && !hasProAccess){
    input.blur();
    rcReady.then(() => { if(hasProAccess) productSearch(q); else showPaywall(); });
    return;
  }
  const box = document.getElementById('productResult');
  document.getElementById('result').style.display = 'none';
  document.getElementById('notCovered').style.display = 'none';
  document.getElementById('emptyState').style.display = 'none';
  box.style.display = 'block';
  box.innerHTML = `<div class="empty-state"><p>Checking prices at Walmart, Target, Amazon, Ulta, Sephora, Macy's, Kohl's and more…</p></div>`;
  input.blur();
  let json = null;
  try {
    const r = await fetch(PRICES_URL + '?q=' + encodeURIComponent(q));
    if(r.ok) json = await r.json();
  } catch(e){}
  if(!json){ box.innerHTML = `<div class="empty-state"><p>Couldn't load prices right now. Try again in a minute.</p></div>`; return; }
  const known = {};
  storeNames.forEach(n => { known[norm(n)] = n; });
  Object.keys(STORE_SEARCH).forEach(n => { known[norm(n)] = known[norm(n)] || n; });
  const seen = {};
  const items = (json.results || []).map(x => ({ ...x, store: known[norm(x.store)] || null }))
    .filter(x => x.store && !seen[x.store] && (seen[x.store] = true)).map(x => {
    const rw = bestReward(x.store);
    const back = rw ? x.price * rw.value / 100 : 0;
    return { ...x, rw, back, net: x.price - back };
  }).sort((a, b) => a.net - b.net);
  if(!items.length){ box.innerHTML = `<div class="empty-state"><p>No prices found at these stores for "${esc(q)}". Try fewer words or the brand name.</p></div>`; return; }
  const w = items[0];
  const shop = x => (x.link && x.link.indexOf('google.') < 0) ? x.link : (STORE_SEARCH[x.store] ? STORE_SEARCH[x.store] + encodeURIComponent(x.title || q) : (DOMAINS[x.store] ? 'https://' + (DOMAINS[x.store].split('.').length > 2 ? '' : 'www.') + DOMAINS[x.store] : ''));
  const wGo = w.rw ? linkFor(w.store, w.rw.id) : '';
  box.innerHTML = `
    <div class="store-strip"><h2>${esc(q)}</h2></div>
    <div class="winner-card" style="margin-top:16px;">
      <div class="winner-name">${esc(w.store)}</div>
      <p class="winner-sub">${esc(w.title)}</p>
      <div class="winner-figures"><div>
        <div class="big">$${w.net.toFixed(2)}</div>
        <div class="label">AFTER CASHBACK${w.rw ? ' · $' + w.price.toFixed(2) + ' minus $' + w.back.toFixed(2) + ' from ' + esc(w.rw.name) : ''}</div>
      </div></div>
      ${wGo ? `<a class="go-btn" href="${wGo}">Go to ${esc(w.rw.name)} first ›</a>` : ''}
      ${shop(w) ? `<a class="join-link" href="${shop(w)}">See it at ${esc(w.store)} ›</a>` : ''}
    </div>
    <div class="rest-label">OTHER STORES, CHEAPEST FIRST</div>
    <div class="alt-list">${items.slice(1).map(x => `
      <div class="price-row">
        <div>
          <div class="name">${esc(x.store)}</div>
          <div class="t">${esc(x.title)}</div>
          ${x.rw ? `<a class="go-link" href="${linkFor(x.store, x.rw.id)}">Go to ${esc(x.rw.name)} ›</a>` : ''}
          ${shop(x) ? `<br><a class="join-link" href="${shop(x)}">See it at ${esc(x.store)} ›</a>` : ''}
        </div>
        <div class="v">$${x.net.toFixed(2)}<small>$${x.price.toFixed(2)}${x.rw ? ' − $' + x.back.toFixed(2) : ''}</small></div>
      </div>`).join('')}
    </div>
    <p class="disclaimer">Prices from Google Shopping, checked just now. Sizes and versions can differ between stores, so check the product name. Open the cashback program first, then shop, so the cashback counts.</p>`;
}

function handleSearch(){
  const q = input.value.trim();
  if(!q) return;
  if(searchMode === 'products'){ productSearch(q); return; }"""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Product search: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Product search added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        t = t.replace("MARKETING_VERSION = 1.3;", "MARKETING_VERSION = 1.4;")
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        t = t.replace('versionName "1.3"', 'versionName "1.4"')
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# 1.4 (part 2): flat-dollar rewards ("Get up to $35 back") shown as dollars, not percent
h = open(p, encoding="utf-8").read()
if "e.flat" in h:
    print("Dollar rewards already in. OK")
else:
    sw = [
      ("""function renderResult(){""",
       """function applyFlat(store, rows){
  const amount = Math.max(1, Number(document.getElementById('amountInput').value) || 100);
  rows.forEach(r => {
    const e = (DATA[store] || {})[r.id] || {};
    if(e.flat && !r.locked && !r.boosted){ r.value = e.flat / amount * 100; r.flat = e.flat; }
  });
  return rows;
}

function renderResult(){"""),
      ("""  const rows = buildRows(currentStore).sort((a,b) => {""",
       """  const rows = applyFlat(currentStore, buildRows(currentStore)).sort((a,b) => {"""),
      ("""  const rows = buildRows(store).filter(r => !r.locked && r.value > 0).sort((a, b) => b.value - a.value);""",
       """  const rows = buildRows(store).filter(r => !r.locked && r.value > 0 && !((DATA[store] || {})[r.id] || {}).flat).sort((a, b) => b.value - a.value);"""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Dollar rewards: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Dollar rewards added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# 1.5: iPhone fix - download the daily file and prices through the phone's own network layer when the web view can't
h = open(p, encoding="utf-8").read()
if "getJSON(" in h:
    print("iPhone download fix already in. OK")
else:
    sw = [
      ("""async function loadRates(){""",
       """const RATES_BACKUPS = [
  'https://cdn.jsdelivr.net/gh/trustfundxx/boostback-rates@main/rates.json',
  'https://boostback-prices.boostback.workers.dev/rates'
];
async function getJSON(url){
  // 1) normal web request
  try {
    const r = await fetch(url, { cache: 'no-store' });
    if(r.ok){ const j = await r.json(); if(j) return j; }
  } catch(e){}
  // 2) native request (works on iPhone where the web view is blocked)
  try {
    const H = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.CapacitorHttp;
    if(H){
      const res = await H.get({ url: url, headers: { 'Accept': 'application/json' } });
      if(res && res.status >= 200 && res.status < 300){
        const d = typeof res.data === 'string' ? JSON.parse(res.data) : res.data;
        if(d) return d;
      }
    }
  } catch(e){}
  return null;
}
async function loadRates(){"""),
      ("""      const r = await fetch(RATES_URL, { cache: 'no-store' });
      if(r.ok) json = await r.json();""",
       """      json = await getJSON(RATES_URL);
      for(let i = 0; !json && i < RATES_BACKUPS.length; i++) json = await getJSON(RATES_BACKUPS[i]);"""),
      ("""    const r = await fetch(PRICES_URL + '?q=' + encodeURIComponent(q));
    if(r.ok) json = await r.json();""",
       """    json = await getJSON(PRICES_URL + '?q=' + encodeURIComponent(q));"""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("iPhone download fix: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("iPhone download fix added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        t = t.replace("MARKETING_VERSION = 1.4;", "MARKETING_VERSION = 1.5;")
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        t = t.replace('versionName "1.4"', 'versionName "1.5"')
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# 1.5 (part 2): ask for an App Store / Play Store review after a few store lookups (Apple/Google decide when to actually show it)
h = open(p, encoding="utf-8").read()
if "InAppReview" in h:
    print("Review prompt already in. OK")
else:
    sw = [
      ("""function selectStore(store){""",
       """function maybeAskForReview(){
  try {
    const n = (parseInt(localStorage.getItem('bb_lookups') || '0', 10) || 0) + 1;
    localStorage.setItem('bb_lookups', String(n));
    if([3, 20, 50].indexOf(n) < 0) return;
    const cap = window.Capacitor;
    if(!cap) return;
    const plug = (cap.Plugins && cap.Plugins.InAppReview) || (typeof cap.registerPlugin === 'function' ? cap.registerPlugin('InAppReview') : null);
    if(plug && plug.requestReview) setTimeout(() => { plug.requestReview().catch(() => {}); }, 1500);
  } catch(e){}
}

function selectStore(store){"""),
      ("""  document.getElementById('result').style.display = 'block';
  renderResult();""",
       """  document.getElementById('result').style.display = 'block';
  renderResult();
  maybeAskForReview();"""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Review prompt: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Review prompt added. OK")

# 1.5 (part 3): new prices on the paywall, $1.99/month and $14.99/year (must match App Store Connect / Play Console)
h = open(p, encoding="utf-8").read()
if "$1.99/mo" in h and "$14.99/y" in h:
    print("Prices already $1.99 / $14.99. OK")
elif h.count("$2.99/mo<") == 1 and h.count("$2.99/month") == 1 and h.count("$19.99/yr") == 1 and h.count("$19.99/year") == 1:
    h = (h.replace("$2.99/mo<", "$1.99/mo<").replace("$2.99/month", "$1.99/month")
          .replace("$19.99/yr", "$14.99/yr").replace("$19.99/year", "$14.99/year")
          .replace("Best value · Save 44%", "Best value · Save 37%"))
    open(p, "w", encoding="utf-8").write(h)
    print("Prices changed to $1.99/month and $14.99/year. OK")
else:
    print("Prices: could not find the spot. Nothing changed.")

# 1.6: Flights tab - cash fares from Google Flights + which points programs and cards can book each airline
h = open(p, encoding="utf-8").read()
if "flightSearch(" in h:
    print("Flights already in. OK")
else:
    sw = [
      ("""  .suggestions{""",
       """  .flight-form{display:none; gap:6px; flex-wrap:wrap; margin-bottom:8px;}
  .flight-form input{flex:1 1 40%; min-width:0; padding:11px 10px; font-size:15px; border:1.5px solid var(--ink); border-radius:2px;
    background:transparent; color:var(--ink); font-family:var(--font-body);}
  .flight-form label{flex:1 1 40%; font-size:11px; color:#8a8577; letter-spacing:0.3px;}
  .flight-form label input{display:block; width:100%; box-sizing:border-box; margin-top:3px;}
  .flight-form button{flex:1 1 100%; padding:12px 0; font-size:15px; background:var(--ink); color:var(--paper); border:none; border-radius:2px; cursor:pointer;}
  .pts{font-size:12px; color:#5d6b57; margin-top:4px; line-height:1.45;}
  .suggestions{"""),
      ("""        <button id="modeProducts" onclick="setMode('products')">Products</button>""",
       """        <button id="modeProducts" onclick="setMode('products')">Products</button>
        <button id="modeFlights" onclick="setMode('flights')">Flights</button>
      </div>
      <div class="flight-form" id="flightForm">
        <input id="fFrom" maxlength="3" placeholder="From (SYR)" autocapitalize="characters">
        <input id="fTo" maxlength="3" placeholder="To (MCO)" autocapitalize="characters">
        <label>Leave<input id="fDate" type="date"></label>
        <label>Return (optional)<input id="fRet" type="date"></label>
        <select id="fCabin" style="flex:1 1 100%; padding:10px; font-size:15px; border:1.5px solid var(--ink); border-radius:2px; background:transparent; color:var(--ink);">
          <option value="economy">Economy</option><option value="premium">Premium economy</option>
          <option value="business">Business</option><option value="first">First</option>
        </select>
        <button onclick="flightSearch()">Find flights</button>"""),
      ("""  document.getElementById('modeProducts').classList.toggle('on', m === 'products');""",
       """  document.getElementById('modeProducts').classList.toggle('on', m === 'products');
  document.getElementById('modeFlights').classList.toggle('on', m === 'flights');
  document.getElementById('flightForm').style.display = m === 'flights' ? 'flex' : 'none';
  document.querySelector('.search-box').style.display = m === 'flights' ? 'none' : '';"""),
      ("""  document.getElementById('chips').style.display = m === 'products' ? 'none' : '';""",
       """  document.getElementById('chips').style.display = m !== 'stores' ? 'none' : '';"""),
      ("""  document.getElementById('emptyState').style.display = m === 'products' ? 'none' : 'block';""",
       """  document.getElementById('emptyState').style.display = m !== 'stores' ? 'none' : 'block';"""),
      ("""function handleSearch(){
  const q = input.value.trim();""",
       """let TRAVEL = null;
async function flightSearch(){
  if(PAYWALL_ENABLED && !hasProAccess){
    rcReady.then(() => { if(hasProAccess) flightSearch(); else showPaywall(); });
    return;
  }
  const v = id => document.getElementById(id).value.trim();
  const from = v('fFrom').toUpperCase(), to = v('fTo').toUpperCase(), date = v('fDate'), ret = v('fRet'), cabin = v('fCabin') || 'economy';
  const box = document.getElementById('productResult');
  document.getElementById('result').style.display = 'none';
  document.getElementById('notCovered').style.display = 'none';
  document.getElementById('emptyState').style.display = 'none';
  box.style.display = 'block';
  if(!/^[A-Z]{3}$/.test(from) || !/^[A-Z]{3}$/.test(to) || !date){
    box.innerHTML = `<div class="empty-state"><p>Type 3-letter airport codes (like SYR and MCO) and pick a date.</p></div>`; return;
  }
  if(document.activeElement) document.activeElement.blur();
  box.innerHTML = `<div class="empty-state"><p>Checking flights ${from} → ${to}…</p></div>`;
  if(!TRAVEL){ const j = await getJSON(RATES_URL); TRAVEL = (j && j.travel) || {programs:{}, airlines:{}}; }
  const json = await getJSON(PRICES_URL + 'flights?from=' + from + '&to=' + to + '&date=' + date + (ret ? '&ret=' + ret : '') + '&cabin=' + cabin);
  if(!json || !json.results){ box.innerHTML = `<div class="empty-state"><p>Couldn't load flights right now. Check the airport codes and try again.</p></div>`; return; }
  if(!json.results.length){ box.innerHTML = `<div class="empty-state"><p>No flights found for ${from} → ${to} on that date.</p></div>`; return; }
  const progsFor = names => {
    const ids = [];
    names.forEach(a => Object.keys(TRAVEL.airlines || {}).forEach(k => {
      if(a.toLowerCase().indexOf(k.toLowerCase()) === 0) (TRAVEL.airlines[k] || []).forEach(id => { if(ids.indexOf(id) < 0) ids.push(id); });
    }));
    return ids.map(id => TRAVEL.programs[id]).filter(Boolean);
  };
  const t = s => (s || '').split(' ')[1] || '';
  const ymd = d => d.slice(2).replace(/-/g, '');
  const dur = m => m ? Math.floor(m / 60) + 'h ' + (m % 60) + 'm' : '';
  const rows = json.results.slice().sort((a, b) => a.price - b.price);
  box.innerHTML = `
    <div class="store-strip"><h2>${from} → ${to}</h2></div>
    <p class="winner-sub" style="margin-top:6px;">${esc(date)}${ret ? ' · return ' + esc(ret) + ' · round-trip prices' : ' · one way'} · ${cabin === 'premium' ? 'premium economy' : cabin}</p>
    <div class="alt-list">${rows.map(f => {
      const ps = progsFor(f.airlines);
      return `<div class="price-row">
        <div>
          <div class="name">${esc(f.airlines.join(' + '))}</div>
          <div class="t">${t(f.depart)} → ${t(f.arrive)} · ${f.stops ? f.stops + (f.stops > 1 ? ' stops' : ' stop') : 'Nonstop'}${f.duration ? ' · ' + dur(f.duration) : ''}</div>
          ${ps.length ? `<div class="pts">Book with points: ${ps.map(p => esc(p.name) + ' (' + esc(p.cards.join(', ')) + ')').join('; ')}</div>` : ''}
        </div>
        <div class="v">$${f.price}</div>
      </div>`; }).join('')}
    </div>
    <a class="go-btn" href="${json.link}" style="margin-top:16px;">See these flights on Google Flights ›</a>
    <a class="join-link" href="https://www.skyscanner.com/transport/flights/${from.toLowerCase()}/${to.toLowerCase()}/${ymd(date)}/${ret ? ymd(ret) + '/' : ''}?cabinclass=${cabin === 'premium' ? 'premiumeconomy' : cabin}&adults=1">Compare on Skyscanner ›</a><br>
    <a class="join-link" href="https://www.kayak.com/flights/${from}-${to}/${date}${ret ? '/' + ret : ''}${cabin === 'economy' ? '' : '/' + cabin}">Compare on Kayak ›</a>
    <p class="disclaimer">Cash fares from Google Flights, checked just now. "Book with points" lists the mileage programs that can book that airline and the cards whose points move to them (ratio card:miles). Points prices change daily, so check the program's site.</p>`;
}

function handleSearch(){
  const q = input.value.trim();"""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Flights: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Flights added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        t = t.replace("MARKETING_VERSION = 1.5;", "MARKETING_VERSION = 1.6;")
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        t = t.replace('versionName "1.5"', 'versionName "1.6"')
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# 1.7: tap a flight to book it on the airline's own site (and the Google Flights search for that trip)
h = open(p, encoding="utf-8").read()
if "AIRSITE" in h:
    print("Flight booking links already in. OK")
else:
    sw = [
      ("""let TRAVEL = null;""",
       """let TRAVEL = null;
const AIRSITE = {'Delta': 'https://www.delta.com', 'United': 'https://www.united.com', 'American': 'https://www.aa.com',
  'Southwest': 'https://www.southwest.com', 'Alaska': 'https://www.alaskaair.com', 'JetBlue': 'https://www.jetblue.com',
  'Spirit': 'https://www.spirit.com', 'Frontier': 'https://www.flyfrontier.com', 'Allegiant': 'https://www.allegiantair.com',
  'Breeze': 'https://www.flybreeze.com', 'Sun Country': 'https://www.suncountry.com', 'Hawaiian': 'https://www.hawaiianairlines.com',
  'Air Canada': 'https://www.aircanada.com', 'Porter': 'https://www.flyporter.com', 'WestJet': 'https://www.westjet.com'};
const airSite = a => { const k = Object.keys(AIRSITE).find(k => (a || '').toLowerCase().indexOf(k.toLowerCase()) === 0); return k ? AIRSITE[k] : ''; };"""),
      ("""          <div class="name">${esc(f.airlines.join(' + '))}</div>""",
       """          <a class="name" style="display:block; color:inherit; text-decoration:none;" href="${airSite(f.airlines[0]) || json.link}">${esc(f.airlines.join(' + '))} ›</a>"""),
      ("""          ${ps.length ? `<div class="pts">Book with points:""",
       """          <a class="go-link" href="${airSite(f.airlines[0]) || json.link}">${airSite(f.airlines[0]) ? 'Book on ' + esc(airSite(f.airlines[0]).replace('https://www.', '')) : 'Book on Google Flights'} ›</a>
          ${ps.length ? `<div class="pts">Book with points:"""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Flight booking links: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Flight booking links added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# 1.6 (part 3): tap a flight -> that exact flight on its date (link comes from the price server, so it can be improved without an app update)
h = open(p, encoding="utf-8").read()
if "f.link || json.link" in h:
    print("Exact-flight links already in. OK")
else:
    sw = [
      ("""href="${airSite(f.airlines[0]) || json.link}">${esc(f.airlines.join(' + '))} ›</a>""",
       """href="${f.link || json.link}">${esc(f.airlines.join(' + '))} ›</a>"""),
      ("""          <a class="go-link" href="${airSite(f.airlines[0]) || json.link}">${airSite(f.airlines[0]) ? 'Book on ' + esc(airSite(f.airlines[0]).replace('https://www.', '')) : 'Book on Google Flights'} ›</a>""",
       """          <a class="go-link" href="${f.link || json.link}">Book this flight ›</a>"""),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Exact-flight links: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Exact-flight links added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# 1.6 (part 4): Android uses its own RevenueCat key (goog_...), iPhone keeps appl_...
h = open(p, encoding="utf-8").read()
if "goog_wtaZGcCyWIxxtxPrMlarqOVlicc" in h:
    print("Android RevenueCat key already in. OK")
else:
    key = "appl_PwqXWdjBhMosezXMTNjCJQYcBFD"
    both = "((window.Capacitor && window.Capacitor.getPlatform && window.Capacitor.getPlatform() === 'android') ? 'goog_wtaZGcCyWIxxtxPrMlarqOVlicc' : 'appl_PwqXWdjBhMosezXMTNjCJQYcBFD')"
    n = h.count("'" + key + "'") + h.count('"' + key + '"')
    if n < 1:
        print("Android RevenueCat key: could not find the spot. Nothing changed.")
    else:
        h = h.replace("'" + key + "'", both).replace('"' + key + '"', both)
        open(p, "w", encoding="utf-8").write(h)
        print("Android RevenueCat key added (%d spot). OK" % n)
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# 1.7: show up to 6 coupon codes per store
h = open(p, encoding="utf-8").read()
a = "const codes = (LIVE_COUPONS[currentStore] || []).filter(c => c && c.code).slice(0, 3);"
if a.replace("slice(0, 3)", "slice(0, 6)") in h:
    print("6 coupon codes already in. OK")
elif h.count(a) == 1:
    open(p, "w", encoding="utf-8").write(h.replace(a, a.replace("slice(0, 3)", "slice(0, 6)")))
    print("Now shows up to 6 coupon codes. OK")
else:
    print("6 coupon codes: could not find the spot. Nothing changed.")

# 1.7: savings stack (your credit cards) + starred stores with bonus-day flags
h = open(p, encoding="utf-8").read()
if "function renderStack(" in h:
    print("Savings stack + starred stores already in. OK")
else:
    JS = r"""// ===== 1.7: savings stack, your cards, starred stores + bonus days =====
const CARDS_URL = 'https://raw.githubusercontent.com/trustfundxx/boostback-rates/main/cards.json';
const HISTORY_URL = 'https://raw.githubusercontent.com/trustfundxx/boostback-rates/main/history.json';
let CARDS = null, USUAL = {};
function lsGet(k, d){ try { const v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch(e){ return d; } }
function lsSet(k, v){ try { localStorage.setItem(k, JSON.stringify(v)); } catch(e){} }
let MY_CARDS = lsGet('bb_cards', []);
let FAVS = lsGet('bb_favs', []);
function pct(v){ return (Math.round(Number(v) * 10) / 10) + '%'; }
function todayISO(){ const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
async function loadExtras(){
  try { CARDS = await getJSON(CARDS_URL); } catch(e){}
  try { const hj = await getJSON(HISTORY_URL); USUAL = (hj && hj.usual) || {}; } catch(e){}
  if(CARDS && CARDS.quarter && CARDS.quarter_info){
    const t = todayISO();
    if(t >= CARDS.quarter.start && t <= CARDS.quarter.end) Object.assign(CARD_INFO, CARDS.quarter_info);
  }
  renderFavs();
  if(currentStore) renderResult();
  if(document.getElementById('view-settings').classList.contains('active')) renderSettings();
}
function cardRate(c, store){
  const cat = (CARDS.categories || {})[store] || 'online';
  const retail = (CARDS.retail || []).indexOf(cat) >= 0;
  let r = c.base || 0;
  if(c.stores && c.stores[store] != null && c.stores[store] > r) r = c.stores[store];
  if(c.cats){
    const cr = c.cats[cat] != null ? c.cats[cat] : (retail ? c.cats.retail : null);
    if(cr != null && cr > r) r = cr;
  }
  const q = CARDS.quarter, rot = c.rotating, t = todayISO();
  if(rot && q && t >= q.start && t <= q.end && rot.rate > r &&
     ((rot.cats || []).indexOf(cat) >= 0 || (rot.stores || []).indexOf(store) >= 0)) return { rate: rot.rate, note: rot.note || '' };
  const n = c.notes || {};
  const note = r > (c.base || 0) ? (n[store] || n[cat] || (retail ? n.retail : '') || '') : '';
  return { rate: r, note };
}
function bestCard(store){
  if(!CARDS) return null;
  let best = null;
  (CARDS.cards || []).forEach(c => {
    if(MY_CARDS.indexOf(c.id) < 0) return;
    const x = cardRate(c, store);
    if(x.rate > 0 && (!best || x.rate > best.rate)) best = { card: c, rate: x.rate, note: x.note };
  });
  return best;
}
function bonusFor(store){
  const u = USUAL[store];
  if(!u || !DATA[store]) return null;
  let best = null;
  for(const id in DATA[store]){
    const e = DATA[store][id] || {}, b = Number(e.base), us = Number(u[id]);
    if(!PROGRAMS[id] || e.flat || !(b > 0) || !(us > 0) || b > 60) continue;
    if(b >= us * 1.5 && b - us >= 1 && b >= 2 && (!best || b > best.rate)) best = { id, name: PROGRAMS[id].name, rate: b, usual: us };
  }
  return best;
}
function renderStack(winner, amount, codes){
  const sb = document.getElementById('starBtn');
  if(sb){ const on = FAVS.indexOf(currentStore) >= 0; sb.textContent = on ? '★' : '☆'; sb.classList.toggle('on', on); }
  const box = document.getElementById('stackCard');
  if(!box) return;
  if(!winner){ box.style.display = 'none'; return; }
  const bc = bestCard(currentStore), bon = bonusFor(currentStore);
  let html = '<div class="coupon-label">YOUR TOTAL STACK</div>';
  if(bon && bon.id === winner.id) html += `<p class="stack-bonus">⚡ ${esc(bon.name)} is paying more than usual here: ${pct(bon.rate)} (usually ${pct(bon.usual)}).</p>`;
  html += `<div class="stack-line"><span>${esc(winner.name)}</span><span>${pct(winner.value)}</span></div>`;
  if(bc){
    const total = winner.value + bc.rate;
    html += `<div class="stack-line"><span>+ your ${esc(bc.card.name)}</span><span>${bc.card.unit === 'x' ? bc.rate + 'x points' : pct(bc.rate)}</span></div>
      <div class="stack-total"><span>= ${bc.card.unit === 'x' ? 'about ' : ''}${pct(total)} back</span><span>$${(total * amount / 100).toFixed(2)}</span></div>`;
    if(bc.note) html += `<p class="stack-note">${esc(bc.note)}</p>`;
    if(bc.card.unit === 'x') html += `<p class="stack-note">Points counted at 1¢ each.</p>`;
  } else {
    html += `<button class="stack-add" onclick="showView('settings')">Add your credit cards to see your full stack ›</button>`;
  }
  if(codes && codes.length){
    const c = codes[0];
    html += `<p class="stack-code">+ use code <strong>${esc(String(c.code))}</strong> at checkout${c.desc ? ' (' + esc(c.desc) + ')' : ''}</p>`;
  }
  box.innerHTML = html;
  box.style.display = 'block';
}
function renderCardPicker(){
  const el = document.getElementById('cardPicker');
  if(!el) return;
  if(!CARDS){ el.innerHTML = '<div class="account-row"><div class="info"><div class="note">Loading cards…</div></div></div>'; return; }
  el.innerHTML = (CARDS.cards || []).map(c => `
    <div class="account-row">
      <div class="info"><div class="name">${esc(c.name)}</div></div>
      <button class="switch ${MY_CARDS.indexOf(c.id) >= 0 ? 'on' : ''}" onclick="toggleMyCard('${c.id}')"></button>
    </div>`).join('');
}
function toggleMyCard(id){
  const i = MY_CARDS.indexOf(id);
  if(i >= 0) MY_CARDS.splice(i, 1); else MY_CARDS.push(id);
  lsSet('bb_cards', MY_CARDS);
  renderCardPicker();
  if(currentStore) renderResult();
}
function toggleFav(){
  if(!currentStore) return;
  const i = FAVS.indexOf(currentStore);
  if(i >= 0) FAVS.splice(i, 1); else FAVS.push(currentStore);
  lsSet('bb_favs', FAVS);
  renderFavs();
  renderResult();
}
function renderFavs(){
  const box = document.getElementById('favBox');
  if(!box) return;
  if(searchMode !== 'stores'){ box.style.display = 'none'; return; }
  const list = FAVS.filter(s => DATA[s]);
  if(!list.length){
    box.innerHTML = '<p class="fav-tip">Tip: tap ☆ next to a store\'s name to save it here. We\'ll flag the days it pays more than usual.</p>';
    box.style.display = 'block';
    return;
  }
  const bon = list.map(s => ({ s, b: bonusFor(s) })).filter(x => x.b);
  let html = '';
  if(bon.length) html += '<div class="fav-label">⚡ BONUS TODAY ON YOUR STORES</div>' + bon.map(x =>
    `<button class="fav-bonus" onclick="selectStore(storeNames[${storeNames.indexOf(x.s)}])"><strong>${esc(x.s)}</strong> · ${esc(x.b.name)} ${pct(x.b.rate)} <span>(usually ${pct(x.b.usual)})</span></button>`).join('');
  html += '<div class="fav-label">★ YOUR STORES</div><div class="fav-chips">' + list.map(s =>
    `<button onclick="selectStore(storeNames[${storeNames.indexOf(s)}])">${esc(s)}</button>`).join('') + '</div>';
  box.innerHTML = html;
  box.style.display = 'block';
}
loadExtras();

"""
    CSS = """  .star-btn{background:none; border:none; font-size:22px; line-height:1; color:var(--gold); cursor:pointer; padding:0 2px;}
  .stack-card{border-style:solid; border-color:var(--ink);}
  .stack-line, .stack-total{display:flex; justify-content:space-between; gap:10px; font-size:14px; padding:3px 0; color:var(--ink);}
  .stack-line span:last-child, .stack-total span:last-child{font-family:var(--font-mono); white-space:nowrap;}
  .stack-total{border-top:1px dashed var(--line); margin-top:6px; padding-top:8px; font-weight:700; font-size:16px;}
  .stack-note, .stack-code{font-size:12px; color:#5a5648; margin:8px 0 0;}
  .stack-bonus{font-size:13px; color:var(--ink); font-weight:600; margin:0 0 8px;}
  .stack-add{margin-top:8px; font-size:12.5px; color:var(--gold-deep); text-decoration:underline; background:none; border:none; padding:0; cursor:pointer; font-family:var(--font-body); text-align:left;}
  #favBox{padding:0 22px;}
  .fav-label{font-size:10.5px; letter-spacing:1px; color:var(--gold-deep); font-weight:600; margin:12px 0 6px;}
  .fav-bonus{display:block; width:100%; text-align:left; padding:10px 12px; margin-bottom:6px; border:1.5px solid var(--gold); background:transparent; border-radius:3px; font-size:13px; color:var(--ink); font-family:var(--font-body); cursor:pointer;}
  .fav-bonus span{color:#8a8577;}
  .fav-chips{display:flex; flex-wrap:wrap; gap:8px;}
  .fav-chips button{font-family:var(--font-body); font-size:12.5px; padding:7px 12px; border-radius:999px; border:1px solid var(--gold); background:transparent; color:var(--ink); cursor:pointer;}
  .fav-tip{font-size:11.5px; color:#8a8577; margin:4px 0 0;}
</style>"""
    sw = [
      ("</style>", CSS),
      ('<h2 id="storeName">—</h2>',
       '<div style="display:flex; align-items:center; gap:6px;"><h2 id="storeName">—</h2><button class="star-btn" id="starBtn" onclick="toggleFav()" title="Save this store">☆</button></div>'),
      ('<a class="join-link" id="winnerJoin" href="#" style="display:none;"></a>\n      </div>\n',
       '<a class="join-link" id="winnerJoin" href="#" style="display:none;"></a>\n      </div>\n      <div class="coupon-card stack-card" id="stackCard" style="display:none;"></div>\n'),
      ('<div class="chips" id="chips"></div>', '<div class="chips" id="chips"></div>\n    <div id="favBox" style="display:none;"></div>'),
      ('<div id="receiptAccounts"></div>',
       '<div id="receiptAccounts"></div>\n\n    <div class="group-label">YOUR CREDIT CARDS</div>\n    <div class="settings-head" style="padding-top:0;"><p>Turn on the cards you have. Each store will show your total: the best reward site plus your best card for that store.</p></div>\n    <div id="cardPicker"></div>'),
      ("document.getElementById('receiptAccounts').innerHTML = receiptIds.map(id => accountRowHTML(id)).join('');",
       "document.getElementById('receiptAccounts').innerHTML = receiptIds.map(id => accountRowHTML(id)).join('');\n  renderCardPicker();"),
      ("document.getElementById('caesarsInfo').textContent = CARD_INFO.caesars;\n}",
       "document.getElementById('caesarsInfo').textContent = CARD_INFO.caesars;\n  renderStack(winner, amount, codes);\n}"),
      ("    FEATURED = (json.featured || []).filter(s => DATA[s]);\n    renderChips();",
       "    FEATURED = (json.featured || []).filter(s => DATA[s]);\n    renderChips();\n    renderFavs();"),
      ("  searchMode = m;\n", "  searchMode = m;\n  renderFavs();\n"),
      ("// ===== RevenueCat Paywall =====", JS + "// ===== RevenueCat Paywall ====="),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Savings stack: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Savings stack + starred stores added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        t = t.replace("MARKETING_VERSION = 1.6;", "MARKETING_VERSION = 1.7;")
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        t = t.replace('versionName "1.6"', 'versionName "1.7"')
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# 1.7: paywall on Android too (it was iPhone only)
h = open(p, encoding="utf-8").read()
a = "const PAYWALL_ENABLED = !!(window.Capacitor && window.Capacitor.getPlatform && window.Capacitor.getPlatform() === 'ios');"
b = "const PAYWALL_ENABLED = !!(window.Capacitor && window.Capacitor.getPlatform && ['ios', 'android'].indexOf(window.Capacitor.getPlatform()) >= 0);"
if b in h:
    print("Android paywall already on. OK")
elif h.count(a) == 1:
    h = h.replace(a, b).replace("No active subscription found for this Apple ID.", "No active subscription found for this account.").replace("Subscriptions only work in the iPhone app.", "Subscriptions only work in the phone app.")
    open(p, "w", encoding="utf-8").write(h)
    print("Android paywall turned on. OK")
else:
    print("Android paywall: could not find the spot. Nothing changed.")

# 1.8: "Cards" tab - which of your cards pays the most anywhere (restaurants, gas, groceries...) + 5% activation reminders
h = open(p, encoding="utf-8").read()
if "function renderCardsMode(" in h:
    print("Cards tab already in. OK")
else:
    JS = r"""// ===== 1.8: Cards tab =====
let PLACE = null;
function fmtDay(iso){ const d = new Date(iso + 'T12:00:00'); return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }); }
function placeRate(c, pl){
  const t = todayISO();
  const store = pl.store || null;
  const cat = store ? ((CARDS.categories || {})[store] || 'other') : pl.id;
  const n = c.notes || {};
  let r = c.base || 0, note = '';
  if(store && c.stores && c.stores[store] != null && c.stores[store] > r){ r = c.stores[store]; note = n[store] || ''; }
  if(c.cats){
    let cr = c.cats[cat];
    if(cat === 'online' && cr == null) cr = c.cats.retail;
    if((c.online_only || []).indexOf(cat) >= 0) cr = null;
    if(cr != null && cr > r){ r = cr; note = n[cat] || (cat === 'online' ? (n.retail || '') : ''); }
  }
  (c.rotations || []).forEach(q => {
    if(t >= q.start && t <= q.end && (q.cats || []).indexOf(cat) >= 0 && q.rate > r){
      r = q.rate; note = q.rate + '% through ' + fmtDay(q.end) + ' if you activated it (up to $1,500)';
    }
  });
  return { rate: r, note };
}
function rateText(c, r){ return c.unit === 'x' ? r + 'x points' : (Math.round(r * 10) / 10) + '%'; }
function activationHTML(){
  const t = todayISO(), soon = new Date(Date.now() + 31 * 864e5).toISOString().slice(0, 10);
  let out = '';
  (CARDS.cards || []).forEach(c => {
    if(MY_CARDS.indexOf(c.id) < 0 || !c.rotations) return;
    c.rotations.forEach(q => {
      const now = t >= q.start && t <= q.end, next = q.start > t && q.start <= soon;
      if(!now && !next) return;
      if(q.activate_by && t > q.activate_by) return;
      out += `<div class="act-row"><strong>${esc(c.name)}:</strong> ${q.rate}% on ${esc(q.label)} ${now ? 'through ' + fmtDay(q.end) : 'starting ' + fmtDay(q.start)}.
        ${c.activate ? `<a class="go-link" href="${esc(c.activate)}">Activate it ›</a>` : ''}
        ${c.activate_note ? `<div class="act-note">${esc(c.activate_note)}</div>` : ''}</div>`;
    });
  });
  return out ? '<div class="coupon-card stack-card"><div class="coupon-label">5% BONUS CATEGORIES ON YOUR CARDS</div>' + out + '</div>' : '';
}
function renderCardsMode(){
  const box = document.getElementById('cardsBox');
  if(!box) return;
  if(!CARDS){ box.innerHTML = '<p class="fav-tip" style="padding:0 22px;">Loading cards…</p>'; return; }
  const places = CARDS.places || [];
  let html = '<p class="cards-intro">Where are you paying? We\'ll tell you which of your cards pays the most there.</p>';
  if(!MY_CARDS.length){
    html += `<div class="coupon-card stack-card"><p class="coupon-desc" style="margin-top:0;">First, turn on the credit cards you have.</p><button class="stack-add" onclick="showView('settings')">Pick your cards ›</button></div>`;
  }
  html += activationHTML();
  html += '<div class="place-grid">' + places.map((pl, i) => `<button class="${PLACE === i ? 'on' : ''}" onclick="pickPlace(${i})">${esc(pl.name)}</button>`).join('') + '</div>';
  if(PLACE !== null && places[PLACE] && MY_CARDS.length){
    const pl = places[PLACE];
    const rows = (CARDS.cards || []).filter(c => MY_CARDS.indexOf(c.id) >= 0)
      .map(c => ({ c, x: placeRate(c, pl) })).filter(o => o.x.rate > 0).sort((a, b) => b.x.rate - a.x.rate);
    if(rows.length){
      const w = rows[0];
      html += `<div class="winner-card"><p class="winner-sub">USE THIS CARD · ${esc(pl.name)}</p><div class="winner-name">${esc(w.c.name)}</div>
        <div class="winner-figures"><div><div class="big">${rateText(w.c, w.x.rate)}</div><div class="label">BACK HERE</div></div></div>
        ${w.x.note ? `<p class="winner-note">${esc(w.x.note)}</p>` : ''}</div>`;
      if(rows.length > 1) html += '<div class="rest-label">YOUR OTHER CARDS HERE</div><div class="alt-list">' + rows.slice(1).map(o => `
        <div class="alt-row"><div><div class="name">${esc(o.c.name)}</div>${o.x.note ? `<div class="note">${esc(o.x.note)}</div>` : ''}</div>
        <div class="value">${rateText(o.c, o.x.rate)}</div></div>`).join('') + '</div>';
      if(rows.some(o => o.c.unit === 'x')) html += '<p class="disclaimer">Points cards show points per $1. Rates are each card\'s standard rewards; check your card\'s app for limits.</p>';
    }
  }
  box.innerHTML = html;
}
function pickPlace(i){
  if(PAYWALL_ENABLED && !hasProAccess){
    rcReady.then(() => { if(hasProAccess) pickPlace(i); else showPaywall(); });
    return;
  }
  PLACE = i;
  renderCardsMode();
  const r = document.querySelector('#cardsBox .winner-card');
  if(r) r.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

"""
    CSS = """  .cards-intro{font-size:13px; color:#5a5648; margin:4px 22px 0; line-height:1.5;}
  .place-grid{padding:14px 22px 8px; display:flex; flex-wrap:wrap; gap:8px;}
  .place-grid button{font-family:var(--font-body); font-size:12.5px; padding:7px 12px; border-radius:999px; border:1px solid var(--line); background:transparent; color:var(--ink); cursor:pointer;}
  .place-grid button.on{background:var(--ink); color:var(--paper); border-color:var(--ink);}
  #cardsBox .winner-card{margin-top:10px;}
  .act-row{font-size:12.5px; color:var(--ink); padding:8px 0; border-top:1px dashed var(--line); line-height:1.45;}
  .act-row:first-of-type{border-top:none; padding-top:0;}
  .act-row .go-link{display:inline-block; margin-top:4px;}
  .act-note{font-size:11px; color:#8a8577; margin-top:3px;}
</style>"""
    sw = [
      ("</style>", CSS),
      ("""<button id="modeFlights" onclick="setMode('flights')">Flights</button>""",
       """<button id="modeFlights" onclick="setMode('flights')">Flights</button>\n        <button id="modeCards" onclick="setMode('cards')">Cards</button>"""),
      ('<div id="productResult" style="display:none;"></div>',
       '<div id="productResult" style="display:none;"></div>\n    <div id="cardsBox" style="display:none;"></div>'),
      ("document.querySelector('.search-box').style.display = m === 'flights' ? 'none' : '';",
       "document.querySelector('.search-box').style.display = (m === 'flights' || m === 'cards') ? 'none' : '';\n  document.getElementById('modeCards').classList.toggle('on', m === 'cards');\n  document.getElementById('cardsBox').style.display = m === 'cards' ? 'block' : 'none';\n  if(m === 'cards') renderCardsMode();"),
      ("  lsSet('bb_cards', MY_CARDS);\n  renderCardPicker();",
       "  lsSet('bb_cards', MY_CARDS);\n  renderCardPicker();\n  if(searchMode === 'cards') renderCardsMode();"),
      ("  renderFavs();\n  if(currentStore) renderResult();\n  if(document.getElementById('view-settings')",
       "  renderFavs();\n  if(searchMode === 'cards') renderCardsMode();\n  if(currentStore) renderResult();\n  if(document.getElementById('view-settings')"),
      ("// ===== RevenueCat Paywall =====", JS + "// ===== RevenueCat Paywall ====="),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Cards tab: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Cards tab added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        t = t.replace("MARKETING_VERSION = 1.7;", "MARKETING_VERSION = 1.8;")
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        t = t.replace('versionName "1.7"', 'versionName "1.8"')
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# Paywall: spell out the trial terms (Google Play subscriptions policy)
h = open(p, encoding="utf-8").read()
if "function trialTerms(" in h:
    print("Trial terms already clear. OK")
else:
    sw = [
      ('<div class="paywall-trial">Start with a 3-day free trial</div>',
       '<div class="paywall-trial" id="paywallTrial">Start with a 3-day free trial</div>'),
      ('<button class="paywall-subscribe" onclick="startPurchase()">START FREE TRIAL</button>',
       '<p class="paywall-terms" id="paywallTerms"></p>\n      <button class="paywall-subscribe" onclick="startPurchase()">START 3-DAY FREE TRIAL</button>'),
      ("""        Free 3-day trial, then $1.99/month or $14.99/year. Cancel anytime in Settings.
        Subscription auto-renews unless canceled 24 hours before period ends.<br><br>""",
       """        <span id="paywallLegal">Free 3-day trial, then $1.99/month or $14.99/year. Cancel anytime in Settings.
        Subscription auto-renews unless canceled 24 hours before period ends.</span><br><br>"""),
      ('<a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/" target="_blank">Terms of Use</a>',
       '<a id="paywallTermsLink" href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/" target="_blank">Terms of Use</a>'),
      ("""  document.getElementById('planMonthly').classList.toggle('selected', plan === 'monthly');
}
""",
       """  document.getElementById('planMonthly').classList.toggle('selected', plan === 'monthly');
  trialTerms();
}
function trialTerms(){
  const android = !!(window.Capacitor && window.Capacitor.getPlatform && window.Capacitor.getPlatform() === 'android');
  const price = selectedPlan === 'monthly' ? '$1.99 a month' : '$14.99 a year';
  const end = new Date(Date.now() + 3 * 864e5).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' });
  const cancel = android
    ? 'Cancel anytime in the Google Play app: tap your profile picture, then Payments & subscriptions, then Subscriptions.'
    : 'Cancel anytime in your iPhone Settings: tap your name, then Subscriptions.';
  document.getElementById('paywallTrial').textContent = 'Free for 3 days, then ' + price;
  document.getElementById('paywallTerms').textContent = 'Your free trial ends on ' + end + '. After that you will be charged ' + price +
    ' until you cancel. Cancel before ' + end + ' and you will not be charged. ' + cancel;
  document.getElementById('paywallLegal').textContent = 'Free 3-day trial, then $1.99/month or $14.99/year, renewing automatically until canceled. ' +
    (android ? 'Manage or cancel in Google Play > Payments & subscriptions > Subscriptions.' : 'Cancel at least 24 hours before the period ends in Settings > your name > Subscriptions.');
  if(android){ const l = document.getElementById('paywallTermsLink'); l.href = 'https://play.google.com/about/play-terms/'; l.textContent = 'Google Play Terms'; }
}
"""),
      ("""function showPaywall(){
  document.getElementById('paywallOverlay').classList.add('active');""",
       """function showPaywall(){
  trialTerms();
  document.getElementById('paywallOverlay').classList.add('active');"""),
      ("</style>", "  .paywall-terms{font-size:12.5px; line-height:1.45; color:var(--paper); opacity:0.85; text-align:center; margin:4px 0 10px;}\n</style>"),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Trial terms: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Trial terms spelled out on the paywall. OK")

# 1.8: modern look (new styles layered on top; no logic changes) + store logos
h = open(p, encoding="utf-8").read()
if "/* ===== modern look ===== */" in h:
    print("Modern look already in. OK")
else:
    CSS = r"""  /* ===== modern look ===== */
  :root{
    --paper:#F4F6F3; --paper-dim:#E8ECE6; --card:#FFFFFF;
    --sage:#17905A; --line:rgba(15,31,22,0.09);
    --font-display:-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Helvetica, Arial, sans-serif;
    --font-mono:-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Helvetica, Arial, sans-serif;
    --shadow:0 1px 2px rgba(15,31,22,0.05), 0 6px 18px rgba(15,31,22,0.07);
  }
  body{-webkit-font-smoothing:antialiased;}
  header{background:linear-gradient(150deg,#0F1F16 0%,#1C3B29 100%); border-bottom:none;
    border-radius:0 0 26px 26px; padding-bottom:22px;}
  header .wordmark{font-weight:800; font-size:27px; letter-spacing:-0.5px; color:#fff;}
  #cardInfoCard{border:none !important;}
  .coupon-label + .act-row{border-top:none; padding-top:0;}
  header p{color:#B9CBB9;}
  .search-wrap{padding-top:16px;}
  .mode-toggle{background:var(--paper-dim); padding:4px; border-radius:14px; gap:4px; margin-bottom:12px;}
  .mode-toggle button{border:none; border-radius:11px; font-weight:600; color:#55645A; padding:9px 0;}
  .mode-toggle button.on{background:var(--card); color:var(--ink); box-shadow:0 1px 4px rgba(15,31,22,0.12);}
  .search-box{background:var(--card); border:none; border-radius:16px; box-shadow:var(--shadow); padding:4px;}
  .search-box input{padding:12px 12px;}
  .search-box .go{border-left:none; border-radius:12px; font-weight:700; letter-spacing:0.3px; padding:12px 18px;}
  .suggestions{border:none; border-radius:14px; box-shadow:var(--shadow); margin-top:6px; overflow:hidden; background:var(--card);}
  .flight-form input{border:none; background:var(--card); border-radius:12px; box-shadow:var(--shadow);}
  .flight-form button{border-radius:14px; font-weight:700;}
  .chips button, .fav-chips button, .place-grid button{background:var(--card); border:none; box-shadow:0 1px 3px rgba(15,31,22,0.10);
    font-weight:500; padding:8px 13px; display:inline-flex; align-items:center; gap:7px;}
  .place-grid button.on{background:var(--ink); color:#fff;}
  .chip-logo{width:18px; height:18px; border-radius:5px; object-fit:contain; background:#fff;}
  .store-strip{align-items:center;}
  .store-strip h2{font-weight:800; font-size:24px; letter-spacing:-0.4px;}
  .store-logo{width:38px; height:38px; border-radius:11px; object-fit:contain; background:#fff; box-shadow:var(--shadow); padding:4px;}
  .winner-card{background:linear-gradient(150deg,#0F1F16 0%,#1F4430 100%); border-radius:22px; padding:22px 20px 20px; box-shadow:0 10px 28px rgba(15,31,22,0.25);}
  .winner-card::before{position:static; display:inline-block; border-radius:999px; padding:4px 11px; font-weight:700; font-size:10.5px;}
  .winner-name{font-weight:800; font-size:26px; letter-spacing:-0.4px; margin-top:12px;}
  .winner-figures{border-top:1px solid rgba(255,255,255,0.12);}
  .winner-figures .big{font-weight:800; font-size:40px; letter-spacing:-1px; font-variant-numeric:tabular-nums;}
  .go-btn{border-radius:14px; font-weight:700; padding:14px; box-shadow:0 4px 12px rgba(224,167,43,0.35);}
  .rest-label, .group-label{font-weight:700; font-size:12px; letter-spacing:0.6px; color:#6B786F;}
  .alt-list{background:var(--card); border-radius:18px; border-top:none; box-shadow:var(--shadow); padding:2px 16px;}
  .alt-row:last-child{border-bottom:none;}
  .alt-row .name{font-weight:600;}
  .alt-row .value{font-weight:700; font-size:16px; font-variant-numeric:tabular-nums;}
  .coupon-card{background:var(--card); border:none; border-radius:18px; box-shadow:var(--shadow);}
  .stack-card{border:none; border-left:4px solid var(--sage);}
  .partner-card{border:none; border-top:4px solid var(--gold);}
  .coupon-code{font-weight:700; background:var(--paper); border:1.5px dashed var(--gold-deep); border-radius:8px; padding:4px 10px; display:inline-block;}
  .coupon-copy{border-radius:10px; font-weight:600; padding:9px 14px;}
  .stack-line span:last-child, .stack-total span:last-child{font-family:var(--font-body); font-variant-numeric:tabular-nums; font-weight:700;}
  .empty-state{background:var(--card); border:none; border-radius:18px; box-shadow:var(--shadow);}
  .empty-state p{border-top:1px solid var(--line);}
  .fav-bonus{background:var(--card); border:none; border-left:4px solid var(--gold); border-radius:14px; box-shadow:var(--shadow);}
  .disclaimer{border-top:none;}
  .settings-head h2{font-weight:800; font-size:26px; letter-spacing:-0.4px;}
  .account-row{background:var(--card); margin:0 22px; padding:14px 16px; border-bottom:1px solid var(--line);}
  .account-row .info .name{font-weight:600;}
  .switch{width:48px; height:28px;}
  .switch::after{width:24px; height:24px; top:2px; left:2px; background:#fff; box-shadow:0 1px 3px rgba(0,0,0,0.25);}
  .switch.on::after{left:22px;}
  nav{background:rgba(255,255,255,0.88); -webkit-backdrop-filter:blur(18px); backdrop-filter:blur(18px); border-top:1px solid var(--line);}
  nav button{color:#7C877F; font-weight:600;}
  nav button.active{color:var(--ink);}
  nav button .icon{font-size:20px;}
  .paywall-overlay{background:linear-gradient(160deg,#0F1F16 0%,#1F4430 100%);}
  .paywall-title{font-family:var(--font-body); font-weight:800; letter-spacing:-0.6px;}
  .paywall-plan{border-radius:16px;}
  .paywall-subscribe{border-radius:16px; font-weight:800;}
</style>"""
    JSL = r"""function logoURL(s){ const d = DOMAINS[s]; return d ? 'https://www.google.com/s2/favicons?sz=128&domain=' + encodeURIComponent(d) : ''; }
function logoImg(s){ const u = logoURL(s); return u ? `<img class="chip-logo" src="${u}" alt="" onerror="this.remove()">` : ''; }
function renderChips(){"""
    sw = [
      ("</style>", CSS),
      ("function renderChips(){", JSL),
      ("""    `<button onclick="selectStore(storeNames[${storeNames.indexOf(s)}])">${s}</button>`).join('');""",
       """    `<button onclick="selectStore(storeNames[${storeNames.indexOf(s)}])">${logoImg(s)}${s}</button>`).join('');"""),
      ('<div style="display:flex; align-items:center; gap:6px;"><h2 id="storeName">—</h2>',
       '<div style="display:flex; align-items:center; gap:10px;"><img class="store-logo" id="storeLogo" alt="" style="display:none;" onerror="this.style.display=\'none\'"><h2 id="storeName">—</h2>'),
      ("  document.getElementById('storeName').textContent = currentStore;",
       "  document.getElementById('storeName').textContent = currentStore;\n  { const lg = document.getElementById('storeLogo'), u = logoURL(currentStore); if(lg){ if(u){ lg.src = u; lg.style.display = ''; } else lg.style.display = 'none'; } }"),
      ("    `<button onclick=\"selectStore(storeNames[${storeNames.indexOf(s)}])\">${esc(s)}</button>`).join('') + '</div>';",
       "    `<button onclick=\"selectStore(storeNames[${storeNames.indexOf(s)}])\">${logoImg(s)}${esc(s)}</button>`).join('') + '</div>';"),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Modern look: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Modern look added. OK")

# 1.8: more eye-catching home (hot deals strip + store tiles with logos and rates) and icon tiles on the Cards tab
h = open(p, encoding="utf-8").read()
if "function renderHot(" in h:
    print("Store tiles + hot deals already in. OK")
else:
    JS = r"""// ===== 1.8: hot deals + store tiles =====
function logoHTML(s, size){
  const LG_COLORS = ['#E4572E','#2E86AB','#17905A','#A23B72','#F18F01','#6C4AB6','#C2185B','#00897B','#5D6D7E','#D4A017'];
  let n = 0; for(const ch of String(s)) n = (n * 31 + ch.charCodeAt(0)) % 997;
  const u = logoURL(s);
  return `<span class="lg" style="width:${size}px;height:${size}px;background:${LG_COLORS[n % LG_COLORS.length]};font-size:${Math.round(size * 0.45)}px;">${esc(String(s).charAt(0).toUpperCase())}${u ? `<img src="${u}" alt="" onerror="this.remove()">` : ''}</span>`;
}
function bestRateOf(s){
  let best = 0;
  for(const id in (DATA[s] || {})){
    const e = DATA[s][id] || {}, b = Number(e.base);
    if(PROGRAMS[id] && !e.flat && b > best && b <= 60) best = b;
  }
  return best;
}
function renderHot(){
  let list = storeNames.map(s => ({ s, b: bonusFor(s) })).filter(x => x.b).sort((a, b) => (b.b.rate - b.b.usual) - (a.b.rate - a.b.usual)).slice(0, 10);
  if(list.length < 4){
    const have = new Set(list.map(x => x.s));
    storeNames.map(s => ({ s, r: bestRateOf(s) })).filter(x => x.r > 0 && !have.has(x.s)).sort((a, b) => b.r - a.r).slice(0, 8 - list.length)
      .forEach(x => list.push({ s: x.s, b: null, r: x.r }));
  }
  if(!list.length) return '';
  return '<div class="hot-title">🔥 Hot right now</div><div class="hot-row">' + list.map((x, i) => `
    <button class="hot-card g${i % 4}" onclick="selectStore(storeNames[${storeNames.indexOf(x.s)}])">
      ${logoHTML(x.s, 38)}
      <div class="hot-store">${esc(x.s)}</div>
      <div class="hot-rate">${pct(x.b ? x.b.rate : x.r)}<small> back</small></div>
      <div class="hot-was">${x.b ? 'usually ' + pct(x.b.usual) + ' · ' + esc(x.b.name) : 'top rate today'}</div>
    </button>`).join('') + '</div>';
}
function renderChips(){
  const list = FEATURED.length ? FEATURED : storeNames.slice(0, 12);
  const el = document.getElementById('chips');
  el.classList.add('home-tiles');
  let hot = ''; try { hot = renderHot(); } catch(e){}
  el.innerHTML = hot + '<div class="hot-title">Popular stores</div><div class="tile-grid">' + list.map(s => {
    const r = bestRateOf(s);
    return `<button class="tile" onclick="selectStore(storeNames[${storeNames.indexOf(s)}])">${logoHTML(s, 44)}<div class="tile-name">${esc(s)}</div>${r ? `<div class="tile-rate">up to ${pct(r)}</div>` : ''}</button>`;
  }).join('') + '</div>';
}
var PLACE_ICON = { dining:'🍔', grocery:'🛒', gas:'⛽', drugstore:'💊', streaming:'📺', entertainment:'🎟️', airline:'✈️', travel:'🏨', transit:'🚕', homeimprovement:'🔨', department:'🛍️', utilities:'💡', online:'💻', other:'💳' };
function placeIcon(pl){ return pl.store ? logoHTML(pl.store, 34) : `<span class="pl-ic">${PLACE_ICON[pl.id] || '💳'}</span>`; }

"""
    CSS = r"""  .home-tiles{display:block; padding:6px 0 4px !important;}
  .home-tiles button.hot-card{color:#fff !important; display:block !important; border-radius:20px !important; padding:14px !important;}
  .home-tiles button.tile{display:flex !important; flex-direction:column; border-radius:18px !important; padding:14px 6px 12px !important;}
  .hot-title{font-weight:800; font-size:17px; letter-spacing:-0.3px; margin:14px 22px 10px; color:var(--ink);}
  .hot-row{display:flex; gap:12px; overflow-x:auto; padding:2px 22px 10px; scroll-snap-type:x mandatory; -webkit-overflow-scrolling:touch;}
  .hot-row::-webkit-scrollbar{display:none;}
  .hot-card{flex:0 0 150px; scroll-snap-align:start; border:none; border-radius:20px; padding:14px; text-align:left; color:#fff; cursor:pointer;
    box-shadow:0 8px 20px rgba(15,31,22,0.18); font-family:var(--font-body);}
  .hot-card.g0{background:linear-gradient(145deg,#FF7A45,#E4572E);}
  .hot-card.g1{background:linear-gradient(145deg,#1FB57A,#0E7A4C);}
  .hot-card.g2{background:linear-gradient(145deg,#7B5CFF,#4A2FBF);}
  .hot-card.g3{background:linear-gradient(145deg,#F5B83D,#D98E04);}
  .hot-card .lg{border:2px solid rgba(255,255,255,0.9);}
  .hot-store{font-weight:700; font-size:14px; margin-top:10px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;}
  .hot-rate{font-weight:800; font-size:30px; letter-spacing:-1px; line-height:1.1; margin-top:2px;}
  .hot-rate small{font-size:13px; font-weight:600; letter-spacing:0;}
  .hot-was{font-size:11px; opacity:0.9; margin-top:2px; line-height:1.3;}
  .tile-grid{display:grid; grid-template-columns:repeat(3,1fr); gap:10px; padding:0 22px 8px;}
  .tile{background:var(--card); border:none; border-radius:18px; box-shadow:var(--shadow); padding:14px 6px 12px; display:flex; flex-direction:column;
    align-items:center; gap:7px; cursor:pointer; font-family:var(--font-body);}
  .tile-name{font-size:12.5px; font-weight:600; color:var(--ink); text-align:center; line-height:1.2;}
  .tile-rate{font-size:11.5px; font-weight:700; color:#fff; background:var(--sage); border-radius:999px; padding:3px 8px;}
  .lg{position:relative; display:inline-flex; align-items:center; justify-content:center; border-radius:30%; color:#fff; font-weight:800; overflow:hidden; flex-shrink:0;}
  .lg img{position:absolute; inset:0; width:100%; height:100%; object-fit:contain; background:#fff; padding:12%;}
  .place-grid{display:grid !important; grid-template-columns:repeat(3,1fr); gap:10px !important;}
  .place-grid button{flex-direction:column; justify-content:center; border-radius:18px !important; padding:14px 6px !important; gap:8px !important;
    font-size:12px !important; font-weight:600 !important; text-align:center; line-height:1.2;}
  .pl-ic{width:38px; height:38px; border-radius:12px; background:var(--paper-dim); display:inline-flex; align-items:center; justify-content:center; font-size:20px;}
  .place-grid button.on .pl-ic{background:rgba(255,255,255,0.15);}
  header{background:radial-gradient(120% 140% at 100% 0%, rgba(224,167,43,0.35) 0%, rgba(224,167,43,0) 45%), linear-gradient(150deg,#0F1F16 0%,#1C3B29 100%) !important;}
</style>"""
    sw = [
      ("</style>", CSS),
      ("""places.map((pl, i) => `<button class="${PLACE === i ? 'on' : ''}" onclick="pickPlace(${i})">${esc(pl.name)}</button>`)""",
       """places.map((pl, i) => `<button class="${PLACE === i ? 'on' : ''}" onclick="pickPlace(${i})">${placeIcon(pl)}${esc(pl.name)}</button>`)"""),
      ("  renderFavs();\n  if(searchMode === 'cards') renderCardsMode();",
       "  renderChips();\n  renderFavs();\n  if(searchMode === 'cards') renderCardsMode();"),
      ("// ===== RevenueCat Paywall =====", JS + "// ===== RevenueCat Paywall ====="),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("Store tiles: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("Store tiles + hot deals added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))

# Trial length: 1 month (must match the free trial offers in App Store Connect and Google Play)
h = open(p, encoding="utf-8").read()
if "1-MONTH FREE TRIAL" in h:
    print("1-month trial wording already in. OK")
else:
    sw = [
      ('Start with a 3-day free trial', 'Start with a 1-month free trial'),
      ('START 3-DAY FREE TRIAL', 'START 1-MONTH FREE TRIAL'),
      ("const end = new Date(Date.now() + 3 * 864e5).toLocaleDateString(",
       "const end = (d => { d.setMonth(d.getMonth() + 1); return d; })(new Date()).toLocaleDateString("),
      ("'Free for 3 days, then ' + price", "'Free for 1 month, then ' + price"),
      ("'Free 3-day trial, then $1.99/month or $14.99/year, renewing automatically until canceled. '",
       "'Free 1-month trial, then $1.99/month or $14.99/year, renewing automatically until canceled. '"),
      ("Free 3-day trial, then $1.99/month or $14.99/year. Cancel anytime in Settings.",
       "Free 1-month trial, then $1.99/month or $14.99/year. Cancel anytime in Settings."),
    ]
    bad = [a[:50] for a, b in sw if h.count(a) != 1]
    if bad:
        print("1-month trial: could not find the spot. Nothing changed.", bad)
    else:
        for a, b in sw: h = h.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(h)
        print("1-month trial wording added. OK")
        x = home + "/ios/App/App.xcodeproj/project.pbxproj"
        t = open(x).read()
        t = re.sub(r"CURRENT_PROJECT_VERSION = (\d+);", lambda m: "CURRENT_PROJECT_VERSION = %d;" % (int(m.group(1)) + 1), t)
        open(x, "w").write(t)
        print("iOS:", sorted(set(re.findall(r"MARKETING_VERSION = [^;]+;|CURRENT_PROJECT_VERSION = \d+;", t))))
        g = home + "/android/app/build.gradle"
        t = open(g).read()
        t = re.sub(r"versionCode (\d+)", lambda m: "versionCode %d" % (int(m.group(1)) + 1), t, count=1)
        open(g, "w").write(t)
        print("Android:", re.findall(r'versionCode \d+|versionName "[^"]+"', t))
