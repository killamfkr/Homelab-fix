# Traffic outreach targets — 2026-12-07

**Scope:** Open Reddit threads only. Match **live** guides on `main` (four posts). Pace **1–2 disclosed comments/day** account-wide (u/SimilarPen6232).

**Disclosure template (adapt, do not paste verbatim every time):**  
“I maintain Homelab Fix (dipolar.cc) and linked my write-up because it matches this setup — disclosure: https://dipolar.cc/disclosure/”

| Rank | Subreddit | Thread | Guide slug | Helpful angle | Disclosure note |
| ---: | --- | --- | --- | --- | --- |
| 1 | r/unRAID | [Immich back up (Compose method)?](https://www.reddit.com/r/unRAID/comments/1n0ras6/immich_back_up_compose_method/) | `unraid-immich-family-backup` | CA-first alternative to compose; built-in DB dumps + Restic for library; never rsync live Postgres appdata | One link to Immich guide; mention you’re the author |
| 2 | r/selfhosted | [Any tips on getting started with reverse proxies like caddy?](https://www.reddit.com/r/selfhosted/comments/1pbae3h/any_tips_on_getting_started_with_reverse_proxies/) | `homelab-reverse-proxy-docker` | IP:port → subdomains; Caddy + Cloudflare DNS-01 without opening WAN :80; router only forwards to Caddy | Disclosure + link only if they want a full Compose walkthrough |
| 3 | r/unRAID | [For those who use *arr, where do you have your VPN setup?](https://www.reddit.com/r/unRAID/comments/1m2g9ll/for_those_who_use_arr_where_do_you_have_your_vpn/) | `unraid-media-center-plex-arr-vpn` | VPN on qBittorrent via Gluetun only; *arr on bridge; CA template path on Unraid | Avoid debating piracy; stick to network layout |
| 4 | r/Proxmox | [Best way to go regarding PBS](https://www.reddit.com/r/Proxmox/comments/1nqx77r/best_way_to_go_regarding_pbs/) | `proxmox-small-homelab-backup` | Separate PBS hardware vs PBS VM + non-PBS backup of PBS; exclude multi-TB media from PBS | Single guide link after answering their Synology/single-node fear |
| 5 | r/Proxmox | [PBS on my homelab and recovering from a failure](https://www.reddit.com/r/Proxmox/comments/1os1vtc/pbs_on_my_homelab_and_recovering_from_a_failure/) | `proxmox-small-homelab-backup` | PBS VM on same host + NFS datastore; restore order: reinstall PVE → rebuild PBS → reattach datastore | Link guide’s `/etc/pve` weekly archive callout |
| 6 | r/unRAID | [World Backup Day – How do I backup Immich](https://www.reddit.com/r/unRAID/comments/1jo3oof/world_backup_day_how_do_i_backup_immich/) | `unraid-immich-family-backup` | Appdata Backup ≠ DB; Immich nightly dumps in library path + separate asset share backup | Thread is older but still indexed; check comments before posting |
| 7 | r/unRAID | [initial arr stack setup (noob)](https://www.reddit.com/r/unRAID/comments/1llnkiv/initial_arr_stack_setup_noob/) | `unraid-media-center-plex-arr-vpn` | Trash-style folders + Gluetun for qBittorrent only; custom docker network optional on Unraid | Point to CA install order (Prowlarr → Sonarr/Radarr → Gluetun → qBit → Plex) |
| 8 | r/selfhosted | [Caddy vs Traefik, which do you use and why?](https://www.reddit.com/r/selfhosted/comments/1jdy2gn/caddy_vs_traefik_which_do_you_use_and_why/) | `homelab-reverse-proxy-docker` | When a single `Caddyfile` beats label sprawl; Cloudflare DNS-01 module for private services | Participate in comparison first; link as “file I keep in git” |
| 9 | r/Proxmox | [Proxmox Backup Server as LXC](https://www.reddit.com/r/Proxmox/comments/1l9xbzb/proxmox_backup_server_as_lxc/) | `proxmox-small-homelab-backup` | Feasible homelab pattern; back up PBS LXC with vzdump; save fingerprint off-box | Don’t oversell same-box PBS for mission-critical |
| 10 | r/unRAID | [restore immich from backup](https://www.reddit.com/r/unRAID/comments/1nblhai/restore_immich_from_backup/) | `unraid-immich-family-backup` | Fresh Postgres container + gunzip pipe to `psql`; file paths must match pre-failure | ChronSyn comment is strong; add CA template reinstall context |
| 11 | r/homelab | [Proxmox backup and restore](https://www.reddit.com/r/homelab/comments/1ja9mbs/proxmox_backup_and_restore/) | `proxmox-small-homelab-backup` | Single-node fear; PBS on spare mini PC; media off PBS job list | Cited in live guide — good SEO alignment |
| 12 | r/unRAID | [Running the arr apps and qBittorrent trough GluetunVPN (Mullvad)](https://www.reddit.com/r/unRAID/comments/1fmx5yl/running_the_arr_apps_and_qbittorrent_trough/) | `unraid-media-center-plex-arr-vpn` | Port maps on Gluetun container; `network_mode: container:gluetun` for qBit only | Older thread; Unraid-specific Gluetun UI tips still helpful |

## Skip / done

| Thread | Reason |
| --- | --- |
| [r/unRAID Immich multi-user](https://www.reddit.com/r/unRAID/comments/1yc8crw/) | Outreach posted 2026-12-07 (Composio) |

## Post-launch queue (not for live-guide outreach)

After Devon publishes and Kira deploys:

- **nzbdav:** [NzbDAV + Plex streaming](https://www.reddit.com/r/selfhosted/comments/1ogaagy/), [Unraid Sonarr empty folder](https://www.reddit.com/r/selfhosted/comments/1ogaagy/) (u/Hotshoot911 thread context), [full-file download trap](https://www.reddit.com/r/selfhosted/comments/1ufx5wg/)
- **decypharr:** [Decypharr + TorBox](https://www.reddit.com/r/TorBoxApp/comments/1n23v90/), [TorBox + homelab](https://www.reddit.com/r/TorBoxApp/comments/1ngogox/), [Decypharr setup](https://www.reddit.com/r/selfhosted/comments/1npx7aa/)

## Guide URLs (canonical)

- https://dipolar.cc/guides/unraid-immich-family-backup/
- https://dipolar.cc/guides/unraid-media-center-plex-arr-vpn/
- https://dipolar.cc/guides/proxmox-small-homelab-backup/
- https://dipolar.cc/guides/homelab-reverse-proxy-docker/