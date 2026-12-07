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
- [ ] **Traffic/monetization (2026-12-07):** Content + plumbing done in workspace; **publish** — merge [PR #7](https://github.com/killamfkr/Homelab-fix/pull/7) + both monetized guides + deploy (`/go/torbox/` not live yet). Outreach queue: `tasks/2026-12-07-traffic-outreach-targets.md` (10 open threads)
- [x] TorBox referral in `src/data/partners.ts` (default + env override). [ ] Eweka partner URL still pending.
- [ ] Backlog briefs (P2–P3): Tailscale subnet router (`research/2026-12-07-tailscale-subnet-router-proxmox.md`), NUT UPS (`research/2026-12-07-nut-ups-unraid-proxmox.md`)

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
