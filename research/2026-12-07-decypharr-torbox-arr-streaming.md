# Research brief: Decypharr + TorBox + *arr (debrid streaming)

**Date:** 2026-12-07  
**Scout:** Rory (browser research)  
**Recommended format:** Monetized how-to — **Unraid/Docker** focus; TorBox referral via **https://dipolar.cc/go/torbox** (no trailing slash in outreach copy)

## Topic

Homelabbers with a full *arr stack want **debrid-cached** grabs without local disk use: **Decypharr** mocks qBittorrent for Sonarr/Radarr, mounts debrid WebDAV via bundled rclone, and drops symlinks into library paths. **TorBox** is the live partner (`partners.ts` → `/go/torbox`).

## Pain points (forum signal)

| Pain | What people say | Guide opportunity |
| --- | --- | --- |
| **TorBox + Decypharr instability** | Uncached-download flag ignored; multiple grabs per episode flood TorBox slots ([r/TorBoxApp](https://www.reddit.com/r/TorBoxApp/comments/1n23v90/)) | Document Sonarr **search-on-add** limits, category folders, and Decypharr repair UI |
| **“Radarr can’t connect to qBittorrent”** | Users put Decypharr user/pass; docs want **Radarr URL + API key in username/password** ([r/selfhosted Decypharr setup](https://www.reddit.com/r/selfhosted/comments/1npx7aa/)) | Step-by-step screenshots for *arr → download client form |
| **Symlinks never appear on Unraid** | Path mismatch: Decypharr reports `/mnt/user/DebridMount/__all__` vs Sonarr remote paths ([Decypharr announcement thread](https://www.reddit.com/r/selfhosted/comments/1mmfqx5/)) | Unified **container path ↔ Unraid user share** table; `network_mode` / custom network |
| **RDT-Client vs Decypharr** | TorBox users default to RDT-Client when Decypharr fails ([r/TorBoxApp Jellyfin thread](https://www.reddit.com/r/TorBoxApp/comments/1nyw18y/)) | Fair comparison: when TorBox Media Center vs Decypharr vs RDT |
| **Low-power / no disk server** | Mini PC + Jellyfin + TorBox symlink goals ([r/TorBoxApp homelab](https://www.reddit.com/r/TorBoxApp/comments/1ngogox/)) | Mount-only library; link media-center VPN guide for hybrid torrent+debrid |
| **Cached torrent not instant** | TrueNAS/Dockge: file cached on RD/TorBox but Decypharr downloads slow torrent ([selfhosted thread](https://www.reddit.com/r/selfhosted/comments/1mmfqx5/)) | Troubleshooting debrid account binding and category names |

## Recommended guide structure (for Devon)

1. **Prereqs:** Existing Prowlarr/Sonarr/Radarr (cross-link [Unraid media center](/guides/unraid-media-center-plex-arr-vpn/)).
2. **TorBox:** Signup CTA → `PartnerCallout` `torbox` + short bonus-days note (referral in `partners.ts`).
3. **Decypharr install:** Official image; enable TorBox provider; set mount folder and per-arr categories (`tv-sonarr`, `movies-radarr`).
4. **\*arr download client:** Host/port to Decypharr; **username = Radarr/Sonarr URL**, **password = API key** (per docs).
5. **Paths on Unraid:** `mnt/user/...` mapping for mount vs library; avoid Plex seeing wrong path.
6. **Ops:** Repair tool for broken symlinks; optional [reverse proxy](/guides/homelab-reverse-proxy-docker/) for Decypharr UI.
7. **Honest limits:** Slot exhaustion, Trakt list imports, alternatives (RDT-Client, TorBox Media Center).

## Recommended title angles (SEO)

- “Decypharr and TorBox on Unraid: Sonarr Libraries Without Local Storage”
- “TorBox + Decypharr: qBittorrent-Shaped Debrid for Radarr and Sonarr”

## Source URLs

- https://www.reddit.com/r/selfhosted/comments/1mmfqx5/decypharr_a_bridge_between_sonarrradarr_and/
- https://www.reddit.com/r/TorBoxApp/comments/1n23v90/decypharr_torbox/
- https://www.reddit.com/r/TorBoxApp/comments/1ngogox/torbox_homeserver_support/
- https://www.reddit.com/r/TorBoxApp/comments/1nyw18y/jellyfinradarrsonarrprowlarr_torbox/
- https://www.reddit.com/r/selfhosted/comments/1npx7aa/decypharr_setup/
- https://github.com/sirrobot01/decypharr
- https://sirrobot01.github.io/decypharr/
- **Referral (outreach):** https://dipolar.cc/go/torbox

## Partner / disclosure

- **TorBox** — live referral; use `/go/torbox` in comments and guide CTA.
- **Disclosure:** https://dipolar.cc/disclosure/

## Differentiation vs nzbdav brief

| | NZBDAV | Decypharr |
| --- | --- | --- |
| Transport | Usenet (NNTP) | Debrid / cached torrents |
| Partner | Eweka (pending URL) | TorBox (live) |
| Client API | SABnzbd | qBittorrent mock |

## Outreach (72h after publish)

See post-launch rows in `tasks/2026-12-07-traffic-outreach-targets.md`. On TorBox threads, mention slot-limit gotchas before dropping referral link.