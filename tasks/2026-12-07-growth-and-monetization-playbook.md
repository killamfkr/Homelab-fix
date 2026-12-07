# Growth & monetization playbook — Homelab Fix (dipolar.cc)

**Goal:** Free, durable traffic + revenue that scales with pageviews and intent (affiliates beat display ads early).

## How money flows (priority order)

| Lever | When it pays | Your status |
| --- | --- | --- |
| **TorBox / Eweka** (partner callouts) | User signs up from a guide | TorBox live via `/go/torbox`; Eweka URL still `#` |
| **AdSense display** | After site approval + slot IDs + traffic | Site “Getting ready”; `ads.txt` live; ad **units** not configured yet |
| **More guides** | Compounds SEO + forum links | 4–6 posts live; monetized nzbdav/decypharr may need merge/deploy on Tower |

**Rule of thumb:** At low traffic, **one TorBox signup beats weeks of AdSense**. Write guides where a partner callout is honest (usenet stack → Eweka; debrid/arr → TorBox; VPN → future Mullvad/etc. only if you join a program).

---

## Free traffic — do these first

### 1. Forum-native help (highest ROI)

- **Reddit** (`r/unRAID`, `r/selfhosted`, `r/homelab`, `r/proxmox`): Reply with real steps; **one** disclosed link to the matching guide when it answers the thread. Pace: **1–2 helpful comments/day** account-wide — avoids spam filters and builds karma (u/SimilarPen6232).
- **Forums:** Unraid forums, Proxmox, TrueNAS — same pattern: solve first, link second.
- **Queue:** Maintain `tasks/YYYY-MM-DD-traffic-outreach-targets.md` with ranked open threads per published slug (Rory sweeps; you or Composio Reddit post when approved).

### 2. SEO compound (medium-term, free)

- **Pain-point titles** that match search: “Immich backup Unraid Postgres”, “Proxmox PBS same host”, “Caddy Cloudflare DNS-01 Docker”.
- **Internal links** in every new post to 2–3 related guides (reverse proxy ↔ media stack ↔ backup).
- **“Built from community threads”** section (already on Immich post) — cite Reddit/forum URLs; builds trust and long-tail queries.
- **Next briefs with search intent:** Tailscale subnet router, NUT UPS shutdown (already in research backlog).

### 3. Distribution without paying

- **GitHub repo README** — one line + link to dipolar.cc (if repo is public).
- **Hacker News / Lobsters** — only when a guide is unusually useful (Immersive backup DR, not every post).
- **Cross-post summaries** — short “what we documented this week” on r/selfhosted **Tuesday** threads when relevant (not standalone link dumps).

### 4. Do **not** waste time early

- Paid ads before $20+/day sustainable RPM is burning cash.
- Buying traffic / link farms — AdSense risk.
- Posting the same link across 10 threads in one day — shadowban risk.

---

## Content cadence (keeps people coming back)

| Rhythm | Owner | Output |
| --- | --- | --- |
| **Forum sweep** | Rory | 3–5 briefs/month in `research/` |
| **Editorial triage** | Marcus | Pick 1 brief → Devon (cron Dec 9+) |
| **Publish** | Devon → Kira | PR + `deploy_static.sh` on Tower |
| **Outreach** | Curt or Marcus (Composio Reddit) | 2–4 disclosed comments/week on queued threads |
| **Partner hygiene** | Curt | Eweka affiliate URL → `.env.partners` → redeploy |

**Target:** **2 new guides/month** minimum; **1 outreach wave** per new guide within 72h of publish.

---

## Monetization checklist (technical)

- [ ] AdSense: wait for approval; add `PUBLIC_ADSENSE_SLOT_ARTICLE` + `PUBLIC_ADSENSE_SLOT_SIDEBAR` to `.env.partners`; redeploy.
- [ ] Eweka: affiliate signup → `PUBLIC_EWEKA_PARTNER_URL` → verify `/go/eweka/` redirects.
- [ ] TorBox: use **https://dipolar.cc/go/torbox** in all outreach (no trailing slash).
- [ ] Track manually at first: note which guide + thread led to signups (TorBox dashboard); double down on that topic family.

---

## Next 7 days (concrete)

1. **Deploy** anything merged but not on Tower (nzbdav/decypharr if in GitHub `main`).
2. **Rory:** Recreate outreach queue — 10 threads for nzbdav + decypharr + immich follow-ups.
3. **Outreach:** 3 comments on highest-intent threads (usenet/debrid/immich backup).
4. **Devon:** Start Tailscale **or** NUT guide from research (whichever Rory brief is sharper).
5. **Curt:** Eweka partner application + AdSense recheck on ads.txt after 24h.
6. **Optional quick win:** Add “Related guides” footer component if not on all posts (internal linking).

---

## Success metrics (simple)

- **Weekly:** sessions (Cloudflare analytics), comments posted, guides published.
- **Monthly:** TorBox referrals, Eweka clicks (once live), AdSense revenue (once active).
- **North star:** Guides that rank on page 1 for a long-tail query + steady Reddit referral traffic.