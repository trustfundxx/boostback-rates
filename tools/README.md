# Daily rate refresh

1. For each store in `tools/sources.json`, open its page and read today's posted rates in this one-line format
   (portals in percent, airlines in miles/points per $, `u` prefix for "up to", blank if not listed, ignore flat-dollar offers):
   `rakuten=;topcashback=;befrugal=;gocashback=;goodshop=;rebatesme=;pricecom=;extrabux=;delta=;american=;united=;southwest=;alaska=`
   Write one line per store to a results file as `Store Name|<that line>` (store names exactly as in sources.json).
1b. Capital One Shopping: for each store in `tools/capitalone_sources.json`, open its page (WebFetch; if blocked for
   provenance, WebSearch with allowed_domains ["capitaloneshopping.com"] for "<store> capital one shopping" first).
   The rate is the line "Get X% back on purchases when you shop on <Store>". Add `;capitalone=X` to that store's line
   (`u` prefix for "up to"). Flat-dollar offers ("Get up to $35 back") are recorded as `capitalone=u$35` (app 1.4+ shows them as dollars).
   Use `capitalone=` (empty) ONLY when the page loaded and shows no rate — that removes Capital One for the store.
   If the page could not be loaded, leave the key out so yesterday's rate stays.
   Stores that are only on the Capital One list still get a line: `Store Name|capitalone=X`.
2. `python3 tools/apply_rates.py rates.json <results file>` — replaces only the portal and airline entries for stores with
   fresh data, sets Capital One's posted rate (keeping a targeted-offer boost only if higher), keeps everything else (Fetch, Ibotta, Amex, Chase, Honey, Active Junky, RetailMeNot, Mr. Rebates),
   and stamps `generated_at` (the app shows it as "updated <date>").
3. `python3 tools/validate.py` must print OK before committing.
4. Commit and push to `main`. The app reads
   https://raw.githubusercontent.com/trustfundxx/boostback-rates/main/rates.json on every launch.

## Links ("Go to <program>" buttons, app 1.3+)
- `programs.<id>.home` = program homepage; `programs.<id>.storeUrl` = per-store template ({domain} from top-level `domains`, {q} = store name).
- `stores.<name>.<id>.url` overrides both for one store. Change any of these here; no app update needed.
- Airline portals (Delta, American, United, Southwest, Alaska/Atmos) share store IDs: `.../me____.htm?gmid=<id>` (Target 18, Kohl's 1792).

## Coupon codes (app 1.3+)
While fetching each Capital One Shopping store page, also list its coupon CODES (skip no-code "deals"). Pick up to 6:
prefer ones with an expiry date or a recent "last used", then most uses; skip expired or obviously unrelated codes.
KEEP codes whose only description is generic (like "<Store> discount available"): use desc "Promo code" for them. Never drop a real code just because its description is vague.
FRESHNESS: add "used" with the page's last-used text for each code (e.g. "2 days ago", "3 hours ago"). Skip codes last used more than 30 days ago and codes whose expiry date has passed. apply_coupons.py also enforces this and shows "used 2 days ago" to shoppers.
Write `{"Store": [{"code": "...", "desc": "<=80 chars", "exp": "Expires Oct 12", "used": "2 days ago"}]}` (exp optional; turn "in 2 days" into a date)
for every store whose page loaded — `[]` when it loaded with no codes. Then `python3 tools/apply_coupons.py rates.json <file>`.

## Sign-up links
`programs.<id>.signup.url` is Maria's personal sign-up link (shown as "New to X? Sign up here ›"). Never change or remove these.

## New stores (tools/new_stores.json)
Stores listed there are created by apply_rates.py the first time any program posts a rate for them (and dropped again if nothing is posted),
or by apply_coupons.py the first time their Capital One page lists a coupon code (they then stay live with the Fetch row).
Their cashbackindex URLs in sources.json are best guesses: if one fails, WebSearch cashbackindex.com for that store's
comparison page, use it, and fix the URL in tools/sources.json (commit that file too).

## Split into 4 parts (one scheduled run each)
There are too many stores for one run, so the refresh is split: `python3 tools/shard.py K 4` lists the stores for part K.
A run for part K only fetches those stores. If the push is rejected because another part pushed first:
`git fetch origin && git reset --hard origin/main`, re-run apply_rates.py and apply_coupons.py with your saved result files,
validate, commit and push again.

## Never force-push
Never use `git push --force` (or -f) on main. If a push is rejected: `git fetch origin && git reset --hard origin/main`, re-apply your changes, and push again. Force-pushing deletes other work (it erased the Flights feature once).

## Fetching websites
Use only the WebSearch and WebFetch tools for cashbackindex.com and capitaloneshopping.com. The shell (curl, wget, Python) is blocked from those sites with a 403 - that is expected, not a problem, and nobody needs to allowlist anything. If WebFetch refuses a URL, WebSearch for the store first (allowed_domains set to that site), then fetch the result link.
