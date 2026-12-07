---
title: "Decypharr on Unraid with TorBox: Debrid Streaming for Sonarr and Radarr"
description: "Run Decypharr in Docker on Unraid, connect TorBox as your debrid provider, and let Sonarr and Radarr import symlinks for Plex without filling the array."
pubDate: 2026-12-07
tags:
  - unraid
  - decypharr
  - torbox
  - debrid
  - sonarr
  - radarr
  - plex
  - docker-compose
category: guides
partners:
  - id: torbox
    why: "Decypharr needs a debrid account during setup; TorBox is the worked example here with a disclosed referral link."
---

## Verdict

**Decypharr** lets Sonarr and Radarr keep their normal **qBittorrent download client** workflow while files live on a **debrid provider** (this guide uses **TorBox**) and stream through **symlinks** in your Plex libraries. On Unraid, deploy **Decypharr with Docker Compose Manager** (or an equivalent compose stack), share **`/mnt` with `rshared`**, pick **DFS** mounting per upstream FAQ, then add Decypharr as qBittorrent in each Arr with **category tags** that match Decypharr’s Arr links. Expect an evening for first cached grabs; TorBox slot exhaustion from bulk Trakt lists is a real ops issue ([r/TorBoxApp](https://www.reddit.com/r/TorBoxApp/comments/1n23v90/decypharr_torbox/)).

**Forum threads this answers:**

- [Decypharr bridge announcement](https://www.reddit.com/r/selfhosted/comments/1mmfqx5/decypharr_a_bridge_between_sonarrradarr_and/) — qBittorrent mock + multi-provider mounts
- [Decypharr stuck when grabs come from Arr](https://www.reddit.com/r/selfhosted/comments/1osi6e4/decypharr_stuck_not_downloading/) — **wrong category** or path mismatch ([ChipMcChip](https://www.reddit.com/r/selfhosted/comments/1osi6e4/decypharr_stuck_not_downloading/))
- [Decypharr + TorBox stability](https://www.reddit.com/r/TorBoxApp/comments/1n23v90/decypharr_torbox/) — slot flooding with list imports; compare TorBox Media Center if you only need a catalog UI
- [RDT-client import paths on Unraid](https://www.reddit.com/r/unRAID/comments/18yjqii/for_people_who_use_rdtclient_how_do_you_get/) — same remote-path discipline as Decypharr
- [RDT-client alternative thread](https://www.reddit.com/r/selfhosted/comments/1ty0a79/anyone_know_of_an_alternative_to_rdtclient_thatll/) — Decypharr as qBittorrent-shaped drop-in

Link back with disclosure if helpful ([disclosure](/disclosure/)). **TorBox referral (disclosed):** [https://dipolar.cc/go/torbox](https://dipolar.cc/go/torbox) — Homelab Fix may receive referral bonus days when you start a paid TorBox plan; terms are on TorBox’s site.

![Decypharr debrid streaming stack](/images/guides/decypharr-torbox-arr-streaming/stack-diagram.svg)

This guide is **debrid streaming**, not the **torrent + VPN** path in the [Unraid media center guide](/guides/unraid-media-center-plex-arr-vpn/). You can run Prowlarr indexers for both, but only one download client should own each quality profile.

## Prerequisites

1. Unraid **6.12+** with Docker.
2. **Docker Compose Manager** from CA (or CLI `docker compose` on the host)—Decypharr needs **FUSE** caps the stock CA single-container flow does not always expose.
3. **Sonarr, Radarr, Prowlarr, Plex** (linuxserver templates from the media center guide are fine).
4. **TorBox** account and **API key** from the TorBox dashboard ([TorBox setup in Decypharr docs](https://docs.decypharr.com/guides/debrid/torbox/)).
5. Shares planned before install:

| Host path | Role |
| --- | --- |
| `/mnt/user/appdata/decypharr` | `config.json` and Decypharr state |
| `/mnt/user/decypharr/qbit` | Simulated qBittorrent download folder (categories `sonarr` / `radarr`) |
| `/mnt/user/media/tv`, `/mnt/user/media/movies` | Arr root folders + Plex libraries |
| `/mnt/user/appdata/sonarr`, `radarr`, `prowlarr`, `plex` | Existing configs |

## Provider comparison (why TorBox here)

| Provider | In this guide | Notes |
| --- | --- | --- |
| **TorBox** | Worked example + [referral link](https://dipolar.cc/go/torbox) | Good for readers already on TorBox; watch download slot limits with large lists ([1n23v90](https://www.reddit.com/r/TorBoxApp/comments/1n23v90/decypharr_torbox/)) |
| **Real-Debrid** | Optional second entry in `config.json` | Same Decypharr steps; swap API key ([Decypharr multi-provider FAQ](https://docs.decypharr.com/help/faq/)) |
| **AllDebrid / Premiumize** | Supported upstream | Useful failover when you configure `minimum_free_slot` |

Decypharr distributes jobs across configured providers; TorBox alone is enough to finish this guide.

## Step 1 — Deploy Decypharr with Compose Manager

![Compose deploy](/images/guides/decypharr-torbox-arr-streaming/fig-02-compose-deploy.svg)

1. Create `/mnt/user/appdata/decypharr/compose.yaml` (Compose Manager: **Compose → Add New Stack** pointing at this file).
2. Place an initial `config.json` in `/mnt/user/appdata/decypharr/configs/` (Decypharr reads `/app` inside the container—map that to `configs` on disk):

```json
{
  "port": 8282,
  "debrids": [
    {
      "provider": "torbox",
      "name": "Torbox",
      "api_key": "YOUR_TORBOX_API_KEY"
    }
  ]
}
```

3. Stack definition from the [Decypharr GitHub quick start](https://github.com/sirrobot01/decypharr):

```yaml
services:
  decypharr:
    image: cy01/blackhole:latest
    container_name: decypharr
    ports:
      - "8282:8282"
    volumes:
      - /mnt:/mnt:rshared
      - /mnt/user/decypharr/qbit:/mnt/user/decypharr/qbit
      - /mnt/user/appdata/decypharr/configs:/app
    restart: unless-stopped
    devices:
      - /dev/fuse:/dev/fuse:rwm
    cap_add:
      - SYS_ADMIN
    security_opt:
      - apparmor:unconfined
    environment:
      - TZ=America/New_York
      - PUID=99
      - PGID=100
```

4. From the stack directory on the host:

```bash
docker compose up -d
```

5. Open `http://<unraid-ip>:8282`, finish onboarding, and copy the **Decypharr API token** from **Settings → Auth** (shown once—store it in your password manager).

### Mount type: prefer DFS

In the Decypharr UI, choose **DFS** for streaming-focused libraries unless you already run external rclone ([Decypharr FAQ mount table](https://docs.decypharr.com/help/faq/)). DFS is the upstream default recommendation for Plex/Jellyfin symlinks.

![Onboarding UI](/images/guides/decypharr-torbox-arr-streaming/fig-03-onboarding.svg)

## Step 2 — TorBox provider

![TorBox API](/images/guides/decypharr-torbox-arr-streaming/fig-04-torbox-api.svg)

1. Sign up via [dipolar.cc/go/torbox](https://dipolar.cc/go/torbox) if you want to support the site with a disclosed referral, or use TorBox directly—the API key step is the same.
2. Paste the API key in **Settings → Debrid providers** (or keep it in `config.json` as above).
3. Run Decypharr’s provider test and confirm **cached** torrents resolve quickly before involving Sonarr.

**TorBox-specific ops:** If you import large Trakt lists into Sonarr, watch TorBox **active download slots**—users report Decypharr enqueueing duplicates when lists bulk-add uncached torrents ([1n23v90](https://www.reddit.com/r/TorBoxApp/comments/1n23v90/decypharr_torbox/)). Stage lists in smaller batches until the queue stabilizes.

## Step 3 — Link Arr instances inside Decypharr

In **Settings → Arrs**, add each instance:

| Field | Sonarr example | Radarr example |
| --- | --- | --- |
| **Type** | Sonarr | Radarr |
| **URL** | `http://sonarr:8989` | `http://radarr:7878` |
| **API key** | From Sonarr → General | From Radarr → General |
| **Category tag** | `sonarr` | `radarr` |

Categories must match what you will type into the qBittorrent download client next ([1osi6e4](https://www.reddit.com/r/selfhosted/comments/1osi6e4/decypharr_stuck_not_downloading/)).

## Step 4 — Mount shared paths on Sonarr, Radarr, and Plex

Edit linuxserver containers to include **both** the simulated download folder and libraries:

| Container | Host → container (identical paths recommended) |
| --- | --- |
| `sonarr` | `/mnt/user/decypharr/qbit` → `/mnt/user/decypharr/qbit` |
| `sonarr` | `/mnt/user/media` → `/mnt/user/media` |
| `radarr` | Same pattern |
| `plex` | `/mnt/user/decypharr/qbit` + `/mnt/user/media` |

![Path alignment](/images/guides/decypharr-torbox-arr-streaming/fig-06-path-mapping.svg)

If Decypharr reports completed files under `/mnt/user/decypharr/qbit/sonarr` but Sonarr looks elsewhere, add **Settings → Download Clients → Remote Path Mappings** only after verifying mounts—identical paths usually avoid mappings ([1ty0a79](https://www.reddit.com/r/selfhosted/comments/1ty0a79/anyone_know_of_an_alternative_to_rdtclient_thatll/)).

## Step 5 — Add Decypharr as qBittorrent in Sonarr and Radarr

![qBittorrent client settings](/images/guides/decypharr-torbox-arr-streaming/fig-05-arr-qbit-client.svg)

Per [Decypharr Arr connection docs](https://docs.decypharr.com/guides/arrs/), use **Arr credentials** as the qBittorrent login:

**Sonarr → Settings → Download Clients → + → qBittorrent**

| Field | Value |
| --- | --- |
| **Name** | `Decypharr` |
| **Host** | `decypharr` |
| **Port** | `8282` |
| **Username** | `http://sonarr:8989` |
| **Password** | Sonarr **API key** (General → Security) |
| **Category** | `sonarr` |
| **Use SSL** | Off on LAN |

Repeat on Radarr with `http://radarr:7878`, Radarr’s API key, and category `radarr`.

Advanced: enable **Remove completed**; leave **Remove failed** off until imports are stable.

**Test** → **Save** on each.

## Step 6 — Prowlarr indexers and a cached test

1. In **Prowlarr**, add torrent indexers you may legally access; sync to Sonarr/Radarr.
2. Pick a release you know is **already cached** on TorBox (manual hash check in TorBox UI).
3. Trigger a search/grab and watch:
   - Decypharr queue shows the torrent moving to ready.
   - Sonarr **Activity** imports a symlink into `/mnt/user/media/tv/...`.
4. Scan Plex libraries rooted at `/mnt/user/media`.

If manual grabs work in Decypharr but Arr-driven grabs stall at “Downloading”, re-check **category spelling** and that the Arr was saved inside Decypharr before configuring the download client ([1osi6e4](https://www.reddit.com/r/selfhosted/comments/1osi6e4/decypharr_stuck_not_downloading/)).

## Step 7 — Remote access (optional)

Expose Plex and the *arr UIs through **Caddy or NPM** per the [homelab reverse proxy guide](/guides/homelab-reverse-proxy-docker/) instead of publishing Decypharr’s `8282` to the internet. Decypharr’s API is powerful—keep it on the LAN or behind SSO.

## Common pitfalls

1. **Missing `rshared` on `/mnt`** — FUSE mounts disappear for sibling containers; symlinks break after restart ([Decypharr compose requirements](https://github.com/sirrobot01/decypharr)).
2. **Category typos** — Arr grabs never land in `/mnt/user/decypharr/qbit/sonarr` ([1osi6e4](https://www.reddit.com/r/selfhosted/comments/1osi6e4/decypharr_stuck_not_downloading/)).
3. **Sonarr looks at debrid mount root** — Wise_Advertising_269’s Unraid thread: mismatched remote paths when Decypharr reports `__all__` but qBittorrent folder mapping points elsewhere ([1mmfqx5](https://www.reddit.com/r/selfhosted/comments/1mmfqx5/decypharr_a_bridge_between_sonarrradarr_and/)).
4. **TorBox slot exhaustion** — bulk list imports; throttle Sonarr or disable uncached grabs until slots clear ([1n23v90](https://www.reddit.com/r/TorBoxApp/comments/1n23v90/decypharr_torbox/)).
5. **Restart order** — bring **Decypharr up before** Arr containers after maintenance so mounts exist when Sonarr scans queues.

## Related guides

- [Unraid media center (torrent + VPN)](/guides/unraid-media-center-plex-arr-vpn/) — when you need indexers that only publish `.torrent` files
- [Homelab reverse proxy](/guides/homelab-reverse-proxy-docker/) — HTTPS for Plex and *arr without WAN admin ports

![Debrid provider options](/images/guides/decypharr-torbox-arr-streaming/fig-07-provider-compare.svg)

## Appendix — Optional second debrid provider

Add another object to `debrids` in `config.json` (see [FAQ](https://docs.decypharr.com/help/faq/)):

```json
{
  "provider": "realdebrid",
  "api_key": "YOUR_RD_KEY",
  "minimum_free_slot": 5
}
```

Decypharr fails over when TorBox slots drop below your threshold. Re-run `docker compose up -d` after editing config.

Official docs: [docs.decypharr.com](https://docs.decypharr.com/) — upstream behavior wins if this guide drifts.