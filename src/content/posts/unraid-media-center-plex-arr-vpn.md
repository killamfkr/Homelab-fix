---
title: "Unraid Media Center: Plex, Sonarr, Radarr, Prowlarr, and qBittorrent Behind VPN"
description: "Build a complete Unraid media pipeline—automated TV and movies through a VPN-protected torrent client, organized by Sonarr and Radarr, and streamed with Plex."
pubDate: 2026-12-07
tags:
  - unraid
  - plex
  - sonarr
  - radarr
  - prowlarr
  - qbittorrent
  - vpn
category: guides
---

## Verdict

You can run a reliable, automated media center on Unraid 6.12+ by installing everything from **Community Applications (CA)**—no compose file required. Chain **Prowlarr → Sonarr/Radarr → qBittorrent (inside Gluetun)** and point **Plex** at finished library folders. Torrent traffic stays on the VPN; your LAN apps talk to qBittorrent only through the Gluetun container. Expect an afternoon for first-time template installs and path tuning; after that, adding *Dune* in Radarr on a Friday night should end with the file in Plex after download and import.

*Updated 2026-12-07: install steps rewritten to use CA templates as the primary path.*

This guide uses **PUID `99` / PGID `100`** (Unraid `nobody:users`) everywhere so container writes match share permissions. Adjust if your array uses a dedicated media user—just keep one pair across every container.

Use indexers and content you are entitled to access. Public indexer names below are examples only.

![Unraid media stack data flow from Prowlarr through VPN-backed qBittorrent to Plex libraries](/images/guides/unraid-media-center/stack-diagram.svg)

## Prerequisites

1. Unraid **6.12+** with **Community Applications** installed.
2. Shares created (cache optional for `appdata`; media can live on the array):
   - `appdata` — container configs
   - `downloads` — torrent staging
   - `media` — finished libraries (or separate `movies` / `tv` shares mapped below)
3. A VPN subscription that supports **WireGuard** or **OpenVPN** (Mullvad, Proton VPN, PIA, and others work with Gluetun—check [Gluetun’s provider list](https://github.com/qdm12/gluetun-wiki/tree/main/setup/providers)).
4. Plex account (free tier is enough to claim the server).
5. In **Settings → Docker**, keep Docker enabled. Default **bridge** networking is fine for Prowlarr, Sonarr, Radarr, and Plex; only qBittorrent uses **Container: gluetun**.

Know your LAN CIDR (example: `192.168.1.0/24`). You will need it for Gluetun’s firewall exceptions.

## CA template map

Install these from **Apps** (Community Applications). Search string is what you type in the CA search box; pick the maintainer’s official template when several appear.

| App | CA search | Recommended template |
| --- | --- | --- |
| Gluetun | `Gluetun` | **Gluetun** by *qmcgaw* (or **binhex-gluetun** if that is what your CA feed lists) |
| qBittorrent | `qbittorrent` | **qbittorrent** by *linuxserver* |
| Prowlarr | `prowlarr` | **prowlarr** by *linuxserver* |
| Sonarr | `sonarr` | **sonarr** by *linuxserver* |
| Radarr | `radarr` | **radarr** by *linuxserver* |
| Plex | `plex` | **plex** by *linuxserver* (Plex Pass features need a **Binhex-Plexpass** or Plex’s own image—optional, **[NEEDS VERIFICATION]**) |

**Install order:** Gluetun → qBittorrent (joined to Gluetun) → Prowlarr → Sonarr → Radarr → Plex. Gluetun must exist before qBittorrent starts.

## Architecture

| App | Role |
| --- | --- |
| **Prowlarr** | Central indexer manager; syncs indexers to Sonarr and Radarr. |
| **Sonarr** | TV automation: search, grab, rename, and move episodes into `/media/tv`. |
| **Radarr** | Movie automation into `/media/movies`. |
| **Gluetun** | VPN client with kill switch; only this container (and apps joined to its network stack) use the tunnel. |
| **qBittorrent** | Torrent download client; **network stack = Gluetun** so traffic cannot leak to your ISP. |
| **Plex** | Streams from finalized folders; no download path required. |

**Path logic:** qBittorrent writes to `downloads/incomplete` and `downloads/complete`. Sonarr/Radarr read the **complete** folder (same host paths mounted into the *arr containers), then **import** hardlink or move into `media/tv` or `media/movies`. Plex libraries point only at those media folders.

**VPN rationale:** Binding qBittorrent to Gluetun means if the VPN drops, Gluetun’s firewall blocks outbound torrent traffic instead of exposing your home IP.

## Storage layout

On the Unraid host:

| Host path | Purpose |
| --- | --- |
| `/mnt/user/appdata/gluetun` | Gluetun state |
| `/mnt/user/appdata/qbittorrent` | qBittorrent config |
| `/mnt/user/appdata/prowlarr` | Prowlarr config |
| `/mnt/user/appdata/sonarr` | Sonarr config |
| `/mnt/user/appdata/radarr` | Radarr config |
| `/mnt/user/appdata/plex` | Plex database and metadata |
| `/mnt/user/downloads/incomplete` | In-progress torrents |
| `/mnt/user/downloads/complete` | Finished torrents (visible to *arr) |
| `/mnt/user/media/tv` | Sonarr root folder |
| `/mnt/user/media/movies` | Radarr root folder |

Inside qBittorrent (container paths):

- `/downloads/incomplete`
- `/downloads/complete`

Map those to the host `downloads` paths. Sonarr/Radarr mount the same `downloads/complete` at an identical container path (e.g. `/downloads/complete`) so **remote path mapping** is often unnecessary when paths match.

### Unraid fields you will see in every CA template

| CA field | What to set |
| --- | --- |
| **Name** | Short container name—use `gluetun`, `qbittorrent`, `prowlarr`, `sonarr`, `radarr`, `plex` so URLs and download-client hosts stay predictable. |
| **Repository** | Filled by the template (do not change unless you know why). |
| **Network Type** | `bridge` (default) for *arr and Prowlarr; **Container Network: gluetun** for qBittorrent; **`host`** for Plex (linuxserver default). |
| **Port mappings** | Add Web UI ports on **Gluetun** (8080) and each *arr app—not on qBittorrent. |
| **Path mappings** | Host share → container path (tables below per app). |
| **PUID / PGID** | `99` / `100` on linuxserver templates. |
| **TZ** | Your zone, e.g. `America/New_York`. |
| **Extra Parameters** | Usually blank; Gluetun templates normally include `NET_ADMIN` and `/dev/net/tun`—add only if a template omits them. |

## Step 1 — Gluetun (CA)

![Community Applications: search Gluetun, linuxserver qbittorrent, prowlarr, sonarr, radarr, and plex](/images/guides/unraid-media-center/fig-02-unraid-apps.svg)

1. Go to **Apps**, search **`Gluetun`**, click **Install** on **Gluetun** by **qmcgaw** (**binhex-gluetun** is an acceptable substitute).
2. On the **Add Container** screen:

| CA field | Value |
| --- | --- |
| **Name** | `gluetun` |
| **Network Type** | `bridge` |
| **Port** | Container `8080` TCP → Host `8080` (qBittorrent Web UI uses this) |
| **Path** | `/mnt/user/appdata/gluetun` → `/gluetun` |

3. Add VPN **Variable** rows from your provider. Example (WireGuard / Mullvad):

![Gluetun environment variables for VPN provider, LAN subnet, and Web UI port](/images/guides/unraid-media-center/fig-03-gluetun-env.svg)

| Variable | Example | Notes |
| --- | --- | --- |
| `VPN_SERVICE_PROVIDER` | `mullvad` | Must match [Gluetun provider names](https://github.com/qdm12/gluetun-wiki/tree/main/setup/providers). |
| `VPN_TYPE` | `wireguard` | Or `openvpn` per provider. |
| `WIREGUARD_PRIVATE_KEY` | `<YOUR_WIREGUARD_PRIVATE_KEY>` | From VPN dashboard. |
| `SERVER_COUNTRIES` | `USA` | Optional filter. |
| `FIREWALL_OUTBOUND_SUBNETS` | `192.168.1.0/24` | Your LAN—allows Sonarr/Radarr/your PC to reach port 8080. |
| `TZ` | `America/New_York` | Time zone. |

4. Click **Apply**. Start **gluetun** on the **Docker** tab; watch **Logs** until the tunnel is healthy.

## Step 2 — qBittorrent (CA, network through Gluetun)

1. **Apps** → search **`qbittorrent`** → install **qbittorrent** by **linuxserver**.
2. Before **Apply**:

| CA field | Value |
| --- | --- |
| **Name** | `qbittorrent` |
| **Network Type** | **Container Network** → **`gluetun`** |
| **Port** | None on qBittorrent—use Gluetun’s 8080 mapping only. |
| **PUID / PGID** | `99` / `100` |
| **WEBUI_PORT** | `8080` |
| **Path** | `/mnt/user/appdata/qbittorrent` → `/config` |
| **Path** | `/mnt/user/downloads` → `/downloads` |

3. Start **qbittorrent** after **gluetun** is healthy. Browse to `http://<unraid-ip>:8080`.

![qBittorrent Web UI reachable on port 8080 through the VPN container](/images/guides/unraid-media-center/fig-04-qbittorrent-webui.svg)

4. Set the Web UI password if the template printed a one-time password in **Logs**.
5. **Settings → Downloads**: save path `/downloads/complete`, incomplete `/downloads/incomplete`.
6. Confirm VPN: Gluetun stays healthy; torrent traffic should not use your ISP WAN IP.

**One-container alternative:** **binhex-qbittorrentvpn** in CA bundles VPN + client—use that container’s name as the download-client host in Sonarr/Radarr if you skip Gluetun.

## Step 3 — Prowlarr (CA)

1. **Apps** → search **`prowlarr`** → **prowlarr** by **linuxserver**.

| CA field | Value |
| --- | --- |
| **Name** | `prowlarr` |
| **Network Type** | `bridge` |
| **Port** | `9696` → `9696` |
| **PUID / PGID** | `99` / `100` |
| **Path** | `/mnt/user/appdata/prowlarr` → `/config` |

2. Open `http://<unraid-ip>:9696`, create credentials.
3. **Indexers → Add indexer** — start with one public example (e.g. a generic public torrent indexer supported by Prowlarr). For private trackers, use credentials you already have.
4. Some sites need **FlareSolverr**; if an indexer test fails with Cloudflare errors, add FlareSolverr from CA and point Prowlarr at it—only when needed.
5. **Settings → Apps → Add application → Sonarr** and **Radarr**. Use each app’s URL (`http://sonarr:8989` or LAN IP if not on shared network) and API key from Sonarr/Radarr **Settings → General**.

![Prowlarr indexers and full sync to Sonarr and Radarr](/images/guides/unraid-media-center/fig-05-prowlarr-sync.svg)

6. Enable **Sync App Indexers** (Full sync) so Sonarr and Radarr receive indexer definitions from Prowlarr.

## Step 4 — Sonarr and Radarr (CA)

### Sonarr (TV)

1. **Apps** → search **`sonarr`** → **sonarr** by **linuxserver**.

| CA field | Value |
| --- | --- |
| **Name** | `sonarr` |
| **Network Type** | `bridge` |
| **Port** | `8989` → `8989` |
| **PUID / PGID** | `99` / `100` |
| **Path** | `/mnt/user/appdata/sonarr` → `/config` |
| **Path** | `/mnt/user/media/tv` → `/tv` |
| **Path** | `/mnt/user/downloads` → `/downloads` |

2. Open `http://<unraid-ip>:8989`. **Settings → Media Management → Root Folders** — add `/tv` (container path).

![Sonarr download client aimed at host gluetun on port 8080](/images/guides/unraid-media-center/fig-06-sonarr-download-client.svg)

3. **Settings → Download Clients → Add → qBittorrent**:
   - Host: `gluetun` (or your Gluetun container name; use LAN IP if hostnames fail)
   - Port: `8080`
   - Username/password: qBittorrent Web UI credentials
   - Category: `tv-sonarr` (create automatically on first grab)
4. **Settings → Profiles** — **HD-1080p** or **Any** is a sane default for v1.
5. **Settings → General → Security** — copy **API key** for Prowlarr.

### Radarr (movies)

1. **Apps** → search **`radarr`** → **radarr** by **linuxserver**.

| CA field | Value |
| --- | --- |
| **Name** | `radarr` |
| **Network Type** | `bridge` |
| **Port** | `7878` → `7878` |
| **PUID / PGID** | `99` / `100` |
| **Path** | `/mnt/user/appdata/radarr` → `/config` |
| **Path** | `/mnt/user/media/movies` → `/movies` |
| **Path** | `/mnt/user/downloads` → `/downloads` |

2. Open `http://<unraid-ip>:7878`. **Settings → Media Management → Root Folders** — add `/movies`:

![Radarr and Sonarr root folder paths mapped to Unraid media shares](/images/guides/unraid-media-center/fig-07-radarr-root-folder.svg)

3. Download client identical to Sonarr; use category `movies-radarr`.
4. Copy API key into Prowlarr if not done yet.

### Remote path mapping

If Sonarr/Radarr complain they cannot find completed downloads, add **Settings → Download Clients → Remote Path Mappings** only when container paths differ—for example, qBittorrent sees `/downloads/complete` but Sonarr sees a different mount. Matching mounts as in this guide usually avoids extra mappings.

## Step 5 — Plex (CA)

1. **Apps** → search **`plex`** → **plex** by **linuxserver** (not Plex Pass–specific unless you install **Binhex-Plexpass** on purpose).

| CA field | Value |
| --- | --- |
| **Name** | `plex` |
| **Network Type** | `host` (linuxserver default—best for DLNA discovery and iGPU passthrough) |
| **PUID / PGID** | `99` / `100` |
| **VERSION** | `docker` |
| **PLEX_CLAIM** | Token from [plex.tv/claim](https://www.plex.tv/claim/) (expires quickly—paste before first start) |
| **Path** | `/mnt/user/appdata/plex` → `/config` |
| **Path** | `/mnt/user/media/tv` → `/tv` |
| **Path** | `/mnt/user/media/movies` → `/movies` |

2. For Intel **hardware transcoding**, edit the template and add a path **`/dev/dri`** → **`/dev/dri`** (Device or path mapping, depending on CA version). AMD/NVIDIA differ—**[NEEDS VERIFICATION]** for your hardware.
3. In Plex **Libraries → Add → Movies** → `/movies`. **TV Shows** → `/tv`.

![Plex library folders for movies and TV on Unraid media shares](/images/guides/unraid-media-center/fig-08-plex-library.svg)

4. **Settings → Server → Library** — disable “empty trash” auto-delete during testing.
5. In Plex **Settings → Transcoder**, enable **Use hardware acceleration** when `/dev/dri` is mapped (Intel iGPU). AMD/NVIDIA device nodes differ—**[NEEDS VERIFICATION]** for your hardware.

## Smoke test

1. In Sonarr, **Add New Series** → pick a show with a small season → **Monitor: First Season** → **Add**.
2. **Manual Search** on one episode → download a release. Watch qBittorrent on port 8080—the torrent should appear with category `tv-sonarr`.
3. When finished, Sonarr should **import** into `/tv` and mark the episode green.
4. In Radarr, **Add New Movie** (e.g. *Dune*), search, download one release; confirm import to `/movies`.
5. In Plex, **Scan library files** on Movies and TV. Play the items on a client.

That is the Friday-night flow: Radarr grab → VPN torrent → import → Plex scan.

## Troubleshooting

- **Permission denied on import** — Confirm all containers use **PUID 99 / PGID 100** and shares are not `readonly` for `downloads` and `media`. Run `chown -R nobody:users` on host paths only if you understand the impact.
- **VPN leak or no connectivity** — Gluetun must be healthy before qBittorrent starts. Recheck `FIREWALL_OUTBOUND_SUBNETS` and provider credentials; torrents should stall if VPN is down (by design).
- **Sonarr cannot connect to qBittorrent** — Host must be the **Gluetun container name**, port **8080**, not qBittorrent’s IP. From Sonarr, use test connection.
- **Wrong download path / imports stuck at 0%** — Align qBittorrent save paths with the `downloads` volume; enable **Use hardlinks** in Sonarr/Radarr only when torrent and library live on the same filesystem.
- **Indexer SSL or API errors** — Re-test in Prowlarr; update indexer URL; add FlareSolverr only for Cloudflare-protected indexers.
- **Plex empty after import** — Library paths must match where Radarr/Sonarr moved files; check naming (Radarr/Sonarr rename formats should be default for v1).

## What you built

A single Unraid stack where indexers flow through Prowlarr, TV and movies automate through Sonarr and Radarr, torrents stay inside Gluetun-backed qBittorrent, and Plex serves the finished libraries—without pointing Plex at your download folder.

Kira can replace placeholder figures with live Unraid screenshots when available; diagram and paths remain valid.

## Appendix — Optional: same stack on plain Docker

Unraid users should follow the CA steps above. If you run Docker Compose on another Linux host, the same images and wiring apply; provider variables are documented in the [Gluetun wiki](https://github.com/qdm12/gluetun-wiki/tree/main/setup).

```yaml
services:
  gluetun:
    image: qmcgaw/gluetun:latest
    container_name: gluetun
    cap_add: [NET_ADMIN]
    devices: [/dev/net/tun:/dev/net/tun]
    ports: ["8080:8080/tcp"]
    environment:
      - VPN_SERVICE_PROVIDER=mullvad
      - VPN_TYPE=wireguard
      - WIREGUARD_PRIVATE_KEY=<YOUR_WIREGUARD_PRIVATE_KEY>
      - SERVER_COUNTRIES=USA
      - FIREWALL_OUTBOUND_SUBNETS=192.168.1.0/24
      - TZ=America/New_York
    volumes: [/mnt/user/appdata/gluetun:/gluetun]
  qbittorrent:
    image: lscr.io/linuxserver/qbittorrent:latest
    network_mode: "service:gluetun"
    environment: [PUID=99, PGID=100, TZ=America/New_York, WEBUI_PORT=8080]
    volumes:
      - /mnt/user/appdata/qbittorrent:/config
      - /mnt/user/downloads:/downloads
  prowlarr:
    image: lscr.io/linuxserver/prowlarr:latest
    ports: ["9696:9696"]
    environment: [PUID=99, PGID=100, TZ=America/New_York]
    volumes: [/mnt/user/appdata/prowlarr:/config]
  sonarr:
    image: lscr.io/linuxserver/sonarr:latest
    ports: ["8989:8989"]
    environment: [PUID=99, PGID=100, TZ=America/New_York]
    volumes:
      - /mnt/user/appdata/sonarr:/config
      - /mnt/user/media/tv:/tv
      - /mnt/user/downloads:/downloads
  radarr:
    image: lscr.io/linuxserver/radarr:latest
    ports: ["7878:7878"]
    environment: [PUID=99, PGID=100, TZ=America/New_York]
    volumes:
      - /mnt/user/appdata/radarr:/config
      - /mnt/user/media/movies:/movies
      - /mnt/user/downloads:/downloads
  plex:
    image: lscr.io/linuxserver/plex:latest
    network_mode: host
    environment: [PUID=99, PGID=100, TZ=America/New_York, VERSION=docker, PLEX_CLAIM=<YOUR_PLEX_CLAIM_TOKEN>]
    volumes:
      - /mnt/user/appdata/plex:/config
      - /mnt/user/media/tv:/tv
      - /mnt/user/media/movies:/movies
```

On compose, `network_mode: service:gluetun` matches Unraid’s **Container Network: gluetun** for qBittorrent.