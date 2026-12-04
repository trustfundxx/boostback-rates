# python3 tools/apply_coupons.py rates.json <coupons.json>
# coupons.json: {"Store": [{"code","desc","exp"?}, ...]} for every store whose page LOADED today.
# A store listed with [] has its codes removed; stores not listed keep yesterday's codes.
# A store from tools/new_stores.json that has no posted rate yet goes live as soon as it has a coupon code
# (shown with the Fetch receipt-scan row); it then stays, and its rates appear once a program posts one.
import json, sys, os, re, datetime
# Freshness: drop codes whose "Expires <Mon> <D>" date has passed, and codes whose "used" (last-used text, like
# "3 days ago") is older than 30 days. A fresh "used" is shown to shoppers in the description ("used 3 days ago").
TODAY = datetime.date.today()
MON = {m: i for i, m in enumerate(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'], 1)}
def expired(c):
    m = re.search(r'([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2})(?:,?\s*(\d{4}))?', str(c.get('exp', '')))
    if not m or m.group(1).lower() not in MON: return False
    y = int(m.group(3)) if m.group(3) else TODAY.year
    try: d0 = datetime.date(y, MON[m.group(1).lower()], int(m.group(2)))
    except ValueError: return False
    if not m.group(3) and (d0 - TODAY).days < -180: d0 = d0.replace(year=y + 1)  # "Jan 5" seen in December
    return d0 < TODAY
def age_days(t):
    t = str(t or '').lower()
    if not t: return None
    if any(w in t for w in ('min', 'hour', 'hr', 'today', 'just now', 'sec')): return 0
    if 'yesterday' in t: return 1
    m = re.search(r'(\d+)\s*(day|week|wk|month|mo|year|yr)', t)
    if not m: return None
    n = int(m.group(1)); u = m.group(2)
    return n * (1 if u == 'day' else 7 if u in ('week', 'wk') else 30 if u in ('month', 'mo') else 365)
def fresh(c):
    if expired(c): return False
    a = age_days(c.get('used'))
    return a is None or a <= 30
def tidy(c):
    c = dict(c); u = str(c.pop('used', '') or '').strip()
    if u and age_days(u) is not None and 'used' not in str(c.get('desc', '')).lower():
        c['desc'] = (str(c.get('desc', '')).strip() + ' · used ' + u).strip(' ·')[:110]
    return c
f, src = sys.argv[1], sys.argv[2]
d = json.load(open(f)); new = json.load(open(src)); C = d.setdefault('coupons', {})
NEWF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'new_stores.json')
NEW = set(json.load(open(NEWF))) if os.path.exists(NEWF) else set()
FETCH_ROW = {'base': 0, 'flat': 0.025, 'note': 'Scan any receipt for at least 25 points (about 3¢). Bigger offers show in the Fetch app.'}
added = []
for store, codes in new.items():
    codes = [tidy(c) for c in codes if c.get('code') and fresh(c)][:6]
    if store not in d['stores'] and store in NEW and codes:
        d['stores'][store] = {'fetch': dict(FETCH_ROW)}; added.append(store)
    if store not in d['stores']: continue
    if codes: C[store] = codes
    else: C.pop(store, None)
for k in list(C):  # also clear out codes already saved whose expiry date has passed
    C[k] = [c for c in C[k] if not expired(c)]
    if not C[k]: C.pop(k)
json.dump(d, open(f, 'w'), indent=1, ensure_ascii=False)
print('stores with coupons:', len(C), '| new stores live via coupons:', added)
