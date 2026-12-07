---
title: "Unraid Usenet Streaming with NzbDAV: CA Setup and Sonarr/Radarr Symlinks"
description: "Install NzbDAV from Community Applications on Unraid, connect any NNTP provider, wire Sonarr and Radarr over the SABnzbd API, and stream to Plex without filling the array."
pubDate: 2026-12-07
tags:
  - unraid
  - nzbdav
  - usenet
  - sonarr
  - radarr
  - plex
  - community-applications
category: guides
---

## Verdict

You can build a **storage-light Plex library on Unraid** by treating **NzbDAV** as a **SABnzbd-compatible download client** for Sonarr and Radarr. Usenet articles stay on your provider until someone presses play; your array holds **symlinks or STRM files**, not multi-gigabyte downloads. Install **NzbDAV from Community Applications (CA)** first, wire **Prowlarr → Sonarr/Radarr → NzbDAV**, then mount the **same host paths** into Plex. Budget an evening if you already run *arr; add time for path debugging if imports “succeed” but folders stay empty.

**Forum threads this answers:**

- [NzbDAV infinite Plex library (update)](https://www.reddit.com/r/selfhosted/comments/1ogaagy/nzbdav_infinite_plex_library_with_usenet_streaming/) — feature overview and Unraid import pain when symlinks cross filesystems ([Hotshoot911](https://www.reddit.com/r/selfhosted/comments/1ogaagy/nzbdav_infinite_plex_library_with_usenet_streaming/))
- [NzbDAV first announcement](https://www.reddit.com/r/selfhosted/comments/1mejsdh/nzbdav_infinite_plex_library_w_usenet_streaming/) — SAB API + Radarr/Sonarr stuck importing ([vzvl21](https://www.reddit.com/r/selfhosted/comments/1mejsdh/nzbdav_infinite_plex_library_w_usenet_streaming/))
- [Help: NzbDAV downloading entire files](https://www.reddit.com/r/selfhosted/comments/1ufx5wg/help_with_nzbdav_its_downloading_the_entire_files/) — **root folder on the mount** forces full copies instead of symlinks
- [Unraid rundown request](https://www.reddit.com/r/selfhosted/comments/1ogaagy/nzbdav_infinite_plex_library_with_usenet_streaming/) — CA + shared paths pattern

If this guide solves your thread, you may link it back on Reddit so the next search finds a CA-first path.

**Maintenance note:** The original [NzbDAV CA template](https://ca.unraid.net/apps/nzbdav-0wbwyje01a2l5q) pointed at an unmaintained image; active development continues as **[InfiniDysk](https://www.infinidysk.com/)** (formerly NzbDAV). This guide documents the **CA-first NzbDAV path** still searched on forums; see [Appendix — InfiniDysk 2.x and compose](#appendix--infinidyisk-2x-and-compose) if you want built-in FUSE instead of an rclone sidecar.

**Want lower ops or debrid-style pricing?** Usenet streaming still needs a **paid NNTP account plus indexers**. If you would rather lean on **cached torrents** and skip NNTP entirely, follow our **[Decypharr on Unraid with TorBox](/guides/decypharr-torbox-arr-streaming/)** guide next—the same Sonarr/Radarr/Plex shape, with TorBox as the storage backend (disclosed referral lives on that page only).

![Usenet streaming stack on Unraid](/images/guides/unraid-nzbdav-usenet-streaming/stack-diagram.svg)

This stack is **Usenet streaming**, not the torrent + VPN pipeline in the [Unraid media center guide](/guides/unraid-media-center-plex-arr-vpn/) and not the **debrid symlink** path in the [Decypharr + TorBox guide](/guides/decypharr-torbox-arr-streaming/). You can run more than one pipeline for different libraries, but each uses its own download client and path layout.

## Prerequisites

1. Unraid **6.12+** with **Docker** and **Community Applications**.
2. **Sonarr, Radarr, and Prowlarr** installed (CA linuxserver templates match our [media center guide](/guides/unraid-media-center-plex-arr-vpn/) wiring).
3. **Plex** (or Jellyfin) with libraries on normal shares—not on the NzbDAV virtual mount.
4. An **NNTP subscription** from any provider that works with SABnzbd-style clients (no affiliate relationship with Homelab Fix; pick whoever you already trust).
5. **PUID `99` / PGID `100`** on linuxserver *arr containers unless your array uses a dedicated owner.

### Usenet provider (optional worked example — Eweka)

NzbDAV only cares about standard NNTP fields. The table below mirrors [Eweka’s public SABnzbd help article](https://help.eweka.nl/kb/article/1294-add-a-usenet-server-in-sabnzbd/)—**not** a paid placement. Sign up at [eweka.nl](https://www.eweka.nl/) if you want that vendor; otherwise substitute your provider’s hostname and limits.

| Field | Example (Eweka) |
| --- | --- |
| Server | `news.eweka.nl` |
| Port | `563` (SSL) or `119` (plain) |
| SSL/TLS | Enabled for port 563 |
| Connections | Up to **20** (per Eweka’s doc) |
| Username / password | From your provider account |

## Storage layout (critical)

Most failed imports are **path mistakes**, not Usenet mistakes ([1ogaagy](https://www.reddit.com/r/selfhosted/comments/1ogaagy/nzbdav_infinite_plex_library_with_usenet_streaming/), [1ufx5wg](https://www.reddit.com/r/selfhosted/comments/1ufx5wg/help_with_nzbdav_its_downloading_the_entire_files/)).

| Host path | Purpose |
| --- | --- |
| `/mnt/user/appdata/nzbdav` | NzbDAV config and database |
| `/mnt/user/nzbdav` | Shared **completed downloads** tree (`completed-symlinks`, STRM output, internal mount) |
| `/mnt/user/media/tv` | Sonarr **root folder** (symlinks only) |
| `/mnt/user/media/movies` | Radarr **root folder** |
| `/mnt/user/appdata/sonarr`, `radarr`, `prowlarr`, `plex` | Existing *arr / Plex configs |

**Two rules:**

1. **Never** set Sonarr/Radarr **root folders** on the NzbDAV/rclone mount—imports will copy whole files through WebDAV ([1ufx5wg](https://www.reddit.com/r/selfhosted/comments/1ufx5wg/help_with_nzbdav_its_downloading_the_entire_files/)).
2. **Every** container that imports or plays media must see **`/mnt/user/nzbdav` and library paths at identical container paths** (symlinks do not survive cross-volume moves).

![Share layout and nzbdav mount](/images/guides/unraid-nzbdav-usenet-streaming/fig-05-shared-paths.svg)

## Step 1 — Install NzbDAV from CA

![Install NzbDAV from Community Applications](/images/guides/unraid-nzbdav-usenet-streaming/fig-02-ca-install.svg)

1. **Apps** → search **`nzbdav`** → install **NzbDAV** from **grtgbln’s** repository ([CA listing](https://ca.unraid.net/apps/nzbdav-0wbwyje01a2l5q)).
2. On the template screen (names vary slightly by feed revision):

| CA field | Suggested value |
| --- | --- |
| **Name** | `nzbdav` |
| **Network** | `bridge` |
| **Port** | Host `3000` → Container `3000` |
| **Path** | `/mnt/user/appdata/nzbdav` → `/config` (or template default config path) |
| **Path** | `/mnt/user/nzbdav` → `/data` (or the template’s data/completed path—**use one host folder for all apps**) |
| **PUID / PGID** | Match your *arr containers (`99` / `100`) |

3. Start the container and open `http://<unraid-ip>:3000`.
4. Complete the web wizard: set **WebDAV credentials**, note the **SABnzbd API key** under automation settings.

If the template version is stale, compare the image tag with [nzbdav-dev/nzbdav releases](https://github.com/nzbdav-dev/nzbdav/releases) before filing issues—CA templates lag upstream.

## Step 2 — Add your NNTP provider inside NzbDAV

![NNTP settings in NzbDAV](/images/guides/unraid-nzbdav-usenet-streaming/fig-03-eweka-nntp.svg)

1. In NzbDAV **Settings**, add your NNTP server (Eweka values in the table above, or your provider’s hostname, port, SSL, and connection cap).
2. **Test** the connection before continuing.
3. Under **completed downloads / symlink** settings, keep output under the shared `/mnt/user/nzbdav` tree (template defaults are fine if every container mounts that host path).

## Step 3 — Mount shared paths on Sonarr, Radarr, and Plex

Edit each running container (**Docker → icon → Edit**) and add **matching** path mappings if they are not already present:

| Container | Add host path | Container path |
| --- | --- | --- |
| `sonarr` | `/mnt/user/nzbdav` | `/mnt/user/nzbdav` |
| `radarr` | `/mnt/user/nzbdav` | `/mnt/user/nzbdav` |
| `plex` | `/mnt/user/nzbdav` | `/mnt/user/nzbdav` |
| `plex` | `/mnt/user/media` | `/mnt/user/media` |

Using the **same container path as the host path** reduces remote-path-mapping guesswork ([1mejsdh](https://www.reddit.com/r/selfhosted/comments/1mejsdh/nzbdav_infinite_plex_library_w_usenet_streaming/)).

Apply changes and restart containers when Unraid prompts you.

## Step 4 — Add NzbDAV as SABnzbd in Sonarr and Radarr

![SABnzbd download client in Sonarr](/images/guides/unraid-nzbdav-usenet-streaming/fig-04-arr-download-client.svg)

In **each** Arr (**Settings → Download Clients → + → SABnzbd**):

| Field | Sonarr | Radarr |
| --- | --- | --- |
| **Name** | `NzbDAV` | `NzbDAV` |
| **Host** | `nzbdav` | `nzbdav` |
| **Port** | `3000` | `3000` |
| **API Key** | From NzbDAV settings | Same |
| **Category** | `tv` (or your NzbDAV TV category) | `movies` |
| **SSL** | Off on LAN | Off on LAN |

Click **Test** → **Save**.

Confirm **root folders** point at `/mnt/user/media/tv` and `/mnt/user/media/movies`—not under `/mnt/user/nzbdav`.

## Step 5 — Prowlarr and a test grab

1. In **Prowlarr**, add Usenet indexers you are entitled to use (same indexers you would use for SABnzbd).
2. **Sync** indexers to Sonarr/Radarr.
3. Add a small release manually. Watch NzbDAV **queue**, then Sonarr **Activity**:
   - NzbDAV should create files under `completed-symlinks`.
   - Sonarr should **import** into `/mnt/user/media/tv/...` with **tiny** symlink/STRM files.

![Import propagation](/images/guides/unraid-nzbdav-usenet-streaming/fig-07-propagation.svg)

If Sonarr logs show a move from `/mnt/user/nzbdav/...` to `/mnt/user/media/...` but the series folder is empty, re-check **identical mount paths** on both containers ([Hotshoot911](https://www.reddit.com/r/selfhosted/comments/1ogaagy/nzbdav_infinite_plex_library_with_usenet_streaming/)).

## Step 6 — Plex libraries

![Plex library paths](/images/guides/unraid-nzbdav-usenet-streaming/fig-06-plex-library.svg)

1. Plex libraries should reference **`/mnt/user/media/tv`** and **`/mnt/user/media/movies`** only.
2. Run a **scan** after the first successful import.
3. Start playback and seek—NzbDAV should fetch byte ranges on demand.

For HTTPS remote streaming, put Plex behind your reverse proxy per the [homelab reverse proxy guide](/guides/homelab-reverse-proxy-docker/) instead of exposing raw port `32400`.

## Common pitfalls

1. **Root folder on the mount** — fills disks and kills seek performance ([1ufx5wg](https://www.reddit.com/r/selfhosted/comments/1ufx5wg/help_with_nzbdav_its_downloading_the_entire_files/)).
2. **Sonarr “imported” but empty series folder** — symlink crossed a filesystem because `/mnt/user/nzbdav` was not mounted the same way in Sonarr and NzbDAV ([1ogaagy](https://www.reddit.com/r/selfhosted/comments/1ogaagy/nzbdav_infinite_plex_library_with_usenet_streaming/)).
3. **SABnzbd client test fails** — wrong API key, wrong container name (`nzbdav` must resolve on the Docker network), or port not published.
4. **Plex “file unavailable”** — Plex container missing the `/mnt/user/nzbdav` mount even though Sonarr imported symlinks.
5. **`.rclonelink` imports rejected** — on rclone appendix mounts, use rclone **1.70.3+** with link preservation so Arr sees real symlinks ([1ogaagy](https://www.reddit.com/r/selfhosted/comments/1ogaagy/nzbdav_infinite_plex_library_with_usenet_streaming/)).
6. **Chasing stale CA images** — check [InfiniDysk](https://www.infinidysk.com/) if you need maintained 2.x features (built-in FUSE, provider catalog).

## Related guides

- **[Decypharr on Unraid with TorBox](/guides/decypharr-torbox-arr-streaming/)** — debrid/cached-torrent streaming with the same *arr libraries; often simpler billing than NNTP + indexers for small homelabs
- [Unraid media center: Plex, *arr, VPN torrents](/guides/unraid-media-center-plex-arr-vpn/) — full local torrent pipeline when you want files on disk
- [Homelab reverse proxy with Docker](/guides/homelab-reverse-proxy-docker/) — HTTPS for Plex and *arr UIs

## Appendix — InfiniDysk 2.x and compose

Unraid readers can stay on **CA NzbDAV** above. If you install **[InfiniDysk 2.x](https://www.infinidysk.com/v2/install/paths/)** on Compose Manager instead, the same path rules apply: **library folders stay normal shares**; only completed symlink/STRM trees touch the mount ([infinidysk path guide](https://www.infinidysk.com/v2/install/paths/)).

For **legacy NzbDAV 1.x** stacks that still use an **rclone sidecar** (not required on InfiniDysk 2.x), keep rclone **only in compose**—not as the primary CA install path:

```yaml
# Optional rclone volume plugin — appendix only; match PUID/PGID to Arr containers.
services:
  nzbdav:
    image: ghcr.io/nzbdav-dev/nzbdav:latest
    container_name: nzbdav
    ports:
      - "3000:3000"
    volumes:
      - /mnt/user/appdata/nzbdav:/config
      - nzbdav-mount:/data
    environment:
      - PUID=99
      - PGID=100
      - TZ=America/New_York
volumes:
  nzbdav-mount:
    driver: rclone
    driver_opts:
      remote: "nzb-dav:"
      allow_other: "true"
      vfs_cache_mode: "full"
      uid: "99"
      gid: "100"
```

Configure the `nzb-dav` remote per your NzbDAV/rclone docs before `docker compose up -d`. Mount **`nzbdav-mount` at the same `/data` path** in Sonarr, Radarr, and Plex as in the main CA section.

Kira can swap lightweight step SVGs for Unraid screenshots when available; paths and field names remain authoritative.