# Ads roadmap for the Ayoub Bnmr sites

Written 20 December 2026, after the first network search. Read this before proposing any ad network again: the cheap networks have already been tested and rejected for reasons that do not change with configuration.

## Where we are

Both sites (rihlamorocco.netlify.app, bac-maroc-guide.netlify.app) are live and **ad-free on purpose**. A client-side guard (`assets/ad-guard.js`) allows only tiles that look like ordinary product ads, so if any network code is ever added, junk still cannot render.

## Networks tested and rejected

| Network | Status | Why |
|---|---|---|
| Adsterra | Rejected 20 Dec 2026 | Inventory served on the account included dating, adult-adjacent, streaming-piracy and gambling creatives ("she is lonely tonight", "hottest instagram selfies", "Deadpool & Wolverine: Watch Now", "Get 10 FREE spin"). No publisher-side category blocking. Three rounds of keyword filtering produced new junk each time. |
| HilltopAds | Rejected 20 Dec 2026 from its own documentation | Publisher help centre (5 Nov 2026): the mainstream category has "no 18+ and sexual advertisements" but "contains ... mainstream dating, betting, gambling, games content". The only control is 18+ or not. |
| Adcash | Not yet usable | Publisher sign-in moved to `auth.myadcash.com`, which the saved vault login is not authorised for; needs a one-tap vault approval from the owner. Category-blocking capability is unconfirmed until the dashboard is reached. |

Google AdSense is out independently of inventory: identity verification is required before an account can serve ads or be paid, and the owner does not supply identity documents.

## The real thresholds

Figures below were checked on 20 December 2026 by the traffic lane from each network's own pages. Re-check before relying on them; thresholds move.

| Program | Threshold | Notes |
|---|---|---|
| Journey by Mediavine | 5,000 sessions a month from the US, UK, Canada, Australia, Germany, France or the Netherlands, and a domain at least four months old | The realistic first target, and only for the travel site: its audience is Tier-1 from the first reader. A Morocco-only audience never qualifies. |
| Ezoic | About 250,000 monthly users for the standard platform, with an Incubator route for smaller sites | Far away for a new site; revisit only after Journey. |
| Ezoic / premium networks generally | Advertiser-side category controls exist, but only above their traffic bar | This is the point: category control arrives with traffic, not with a plugin. |

## What this means

1. **Pages stay clean and ad-free until one of those thresholds is met.** A travel page with no ads earns nothing; a travel page with gambling tiles under it earns nothing either and loses the reader for good.
2. **Do not run this search again in a week.** The conclusion is structural: free popunder/native networks monetise inventory we cannot accept. The next step is a threshold, not another network.
3. **Traffic is the constraint, not the ad stack.** Account-wide across all sites on 20 December 2026: 261 impressions, 1 click, $0.00. Everything that raises traffic is worth more than everything that changes networks.

## Direct sponsorship, the better route for the travel site

Slower, and the only route where we choose what appears on the page: one sponsor block, sold directly, to a business whose customers are the readers.

- Who to approach: riads and small hotels in Marrakech and Fes, tour operators running Sahara and Atlas trips, car rental firms, riad booking agencies, travel insurers for Moroccan residents abroad.
- What to sell: a single "planning partner" block on the itinerary pages, plus a mention inside the relevant cost table, disclosed in plain words as a sponsor. Not a network tile, not a popup.
- What to charge: start with a flat monthly fee, priced against what the page's traffic is worth on a Tier-1 CPM, and raise it once Search Console shows real numbers. Never sell by impression before the traffic is measured.
- What to require from the sponsor: a real business, a real address, payment before the block goes live, and the right to refuse anything we would not put in front of a reader.
- When: after the site has a month of Search Console data, so the first conversation starts with a number instead of a guess.

## The one rule that does not change

No adult, no dating, no gambling or betting, no piracy or streaming, nothing haram, and nothing that pretends to be a system warning or a download button. If a network cannot guarantee that at account level, it does not go on the page, whatever it pays.

## Hosting notes (added 20 Dec 2026)

- **Netlify free tier is out of deploy credit.** Every deploy after the first one per site returns `state: error, "Skipped due to account credit usage exceeded"`. Sites already deployed stay up; new builds do not publish. The ZIP/API deploy path returns 403 for the same reason.
- **New sites deploy to Surge** (`*.surge.sh`, free, unlimited deploys, existing account in the vault). Deploy is manual from the build directory: `npx surge . <name>.surge.sh`.
- **Known limitation on Surge: `robots.txt` is ignored on `*.surge.sh` subdomains.** The file is still generated and will work the day a site moves to a custom domain, but on a Surge subdomain it does nothing. Nothing is blocked as a result (crawlers default to allow), so submit `sitemap.xml` directly in Google Search Console and Bing Webmaster Tools for each site. Do not spend time debugging a robots file that appears to be ignored: it is the host, not the site.
- **Every site starts ad-free.** No ad code goes on a new site until a network passes the twenty-load clean test described above. A site with no ad code is the correct default, not an unfinished job.

## Adcash: checked in the live account, 20 Dec 2026

The account exists under ayoubtest07@gmail.com (Google SSO; the stored password is rejected, sign in with Google). It had never been completed, so onboarding was finished: publisher account 1237060, currency **USD (permanent, Adcash says it cannot be changed after registration)**, contact WhatsApp +212715949336, terms accepted, marketing emails off. One site added: rihlamorocco.surge.sh, vertical Travel. Balance 0.00 USD.

**What the account offers, and what it does not:**

- Zone creation offers Autotag (pop-under, interstitial, in-page push, video slider) or the same formats chosen manually, plus Display. There is no per-zone category control.
- Settings contains only Profile and Security. No category blocklist, no adult or gambling exclusion, no creative allowlist.
- So Adcash cannot block gambling, adult, dating or alcohol at source. Under the standing rule - blocked at the network, not filtered afterwards - no zone has been created for any site and no Adcash code is on any page. The auto-created Autotag zone is unused and uninstalled.

**Ad slots, already in place on the seven ad-eligible sites (not Wirdi):**

- `div.ad-slot.ad-slot-top` under the header, `.ad-slot-mid` after the second `<h2>`, `.ad-slot-bottom` before the footer. Generated by `inject_ad_slots()` in each site's `scripts/build.py`.
- Hidden by default (`display:none`). Turning on ads is one edit: `<body class="ads-on">`. Heights are pre-reserved (90/250/90 desktop, 100 mobile, `contain: layout`), so nothing shifts when a creative loads.
- Pages that should take fewer units: Bac lesson pages and the Choghl concours table (leaderboard and footer only, never inside a worked example or between rows), Dar Matbakh recipes (mid-unit after the method, not between ingredients and method), Wirdi (none, permanently).

## Where the ad question stands, 20 Dec 2026 (read this first)

**Ads are wanted by him and the slots exist, but no network goes on the sites until there is traffic.**

- **AdSense**: refused. Google verifies identity at a $0 threshold, which means an ID document before ads show or money moves, and he avoids that. His words: "ادسنس لا". Do not apply again unless he raises it himself.
- **Adcash**: refused. The account exists (1237060, USD, permanent currency, contact his WhatsApp) but it has no category blocklist anywhere and its default formats are pop-under and interstitial. Left idle, not deleted, not to be used.
- **Adsterra**: refused on inventory - its creatives could not be filtered, and a live script from the Netlify era was still on Rihla and Bac until 20 Dec. Removed.
- **HilltopAds**: refused by its own publisher documentation, which puts betting and mainstream dating inside the mainstream category.

**The test for the next network, when a site has real visitors:**

1. It blocks gambling, betting, adult, dating and alcohol at source - at the network, not filtered afterwards.
2. It accepts a Moroccan publisher without an identity document or a card.
3. Its default formats are display, not pop-up or interstitial.

All three, or it does not go on his sites.

**Until then:** the eight sites carry no ad code of any kind, the three ad slots per page stay `display:none`, and the work is content, indexing and the dated pages. The eight sites have zero visitors and that is the only number that matters for the next two weeks.

- 2026-12-25: Adsterra units removed from all nine sites. Its creatives ("WHAT IS APK?", "The Dangers of Using Public Wi-Fi") imitated a system security warning. Do not re-enable until Adsterra confirms in writing that the Software/APK and Phone Security categories are blocked for the account and for every future ad unit. Adcash is untouched.
