# TEAM MEMORY — HOMELAB PUBLICATION

## Site Identity
- **Site title:** Homelab Fix
- **Publication team (public copy):** HomeLab Publication Team
- **Public (canonical):** https://dipolar.cc — AdSense root domain (2026-12-07). Legacy: https://homelab.dipolar.cc (redirect or deprecate via tunnel)
- **Focus:** Home labs, OS comparisons (Proxmox, Unraid, TrueNAS, Ubuntu, ZimaOS), Docker Compose setups, and troubleshooting.
- **Target Audience:** DIY self-hosters and homelab enthusiasts.
- **Unraid guides:** Prefer Community Applications templates; compose in appendix only.

## Active Pipeline
- [x] Forum sweep + P1 pair published (2026-12-07, PR #5 → `main` `431cd70`)
- [x] `unraid-immich-family-backup` published + outreach on r/unRAID `1yc8crw` (2026-12-07, Composio Reddit)
- [x] Monetization plumbing merged (#7 #8); live: `dipolar.cc/disclosure/`, `https://dipolar.cc/go/torbox`, `ads.txt`. Four guides on site; **no nzbdav/decypharr posts on `main` yet**.
- [x] **Rory revenue sprint handoff (2026-12-07):** `tasks/2026-12-07-traffic-outreach-targets.md` (12 live-guide threads); `research/2026-12-07-unraid-nzbdav-usenet-streaming.md`; `research/2026-12-07-decypharr-torbox-arr-streaming.md`.
- [ ] **Revenue sprint (2026-12-07, Marcus → Devon/Kira):** Two monetized drafts from nzbdav/decypharr briefs (Devon); PR + Tower deploy (Kira).
- [x] TorBox referral in `src/data/partners.ts`. [ ] **Eweka affiliate:** deferred — program favors **established sites**; NZBDAV guide is traffic/SEO + link to TorBox guide, not Eweka CTA. Revisit affiliate apply after months of posts + traffic. [ ] AdSense slot IDs when approved.
- [ ] Backlog briefs (P2–P3): Tailscale subnet router (`research/2026-12-07-tailscale-subnet-router-proxmox.md`), NUT UPS (`research/2026-12-07-nut-ups-unraid-proxmox.md`)

## Growth & profit (standing plan — 2026-12-07)
- **Playbook:** `tasks/2026-12-07-growth-and-monetization-playbook.md` — free traffic (forum help + SEO), 2 guides/month, outreach per launch.
- **Revenue priority (2026-12-07):** **TorBox** (Decypharr guide + outreach) first; AdSense when approved; Eweka affiliate **not** near-term.
- **Outreach:** Queue `tasks/2026-12-07-traffic-outreach-targets.md` (12 threads, 4 live guides). Immich `1yc8crw` done. Spot-check top 3 threads before comment.
- **In flight:** Devon — nzbdav (no Eweka callout) + decypharr (TorBox); Kira — PR/deploy.

## Published Archive (Do Not Duplicate)
- 2026-12-07 | unraid-media-center-plex-arr-vpn | unraid, plex, sonarr, radarr, prowlarr, qbittorrent, vpn, gluetun
- 2026-12-07 | proxmox-small-homelab-backup | proxmox, pbs, backup, vzdump, disaster-recovery
- 2026-12-07 | homelab-reverse-proxy-docker | caddy, traefik, npm, cloudflare, dns-01, docker
- 2026-12-07 | unraid-immich-family-backup | unraid, immich, postgres, iphone, family-photos, backup, ca

## Recurring Community Pain Points
- **Proxmox disaster recovery:** Single-node users fear total loss; debate PBS on spare hardware vs same host; host `/etc/pve` not in PBS; TB-scale media needs rsync/restic apart from VM backups.
- **Reverse proxy paralysis:** NPM fatigue; Traefik labels vs Caddyfile; Cloudflare DNS-01; moving off `IP:port` without exposing WAN admin UIs.
- **Unraid Immich + Postgres:** Compose vs CA templates; appdata copies while DB running corrupt restores; family multi-phone onboarding; backup job sprawl (ZFS + Duplicacy + cloud).
- **Remote homelab access:** Tailscale subnet router on Proxmox LXC (`tun`, IP forward, approve routes); avoid public Proxmox :8006.
- **UPS / graceful shutdown:** NUT master on Unraid (USB UPS); **nut-client on Proxmox host** (not LXC) to stop VMs; staggered shutdown vs auto-power-on after outage.
