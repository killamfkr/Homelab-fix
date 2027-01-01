---
title: "Ether on Ubuntu and Unraid: TorBox On-Demand Plex Without Filling the Disk"
description: "Install braedonsaunders/ether with Docker on Ubuntu Server or Unraid, connect TorBox and an indexer, and browse the TMDB catalogue in Plex apps without Sonarr, WebDAV mounts, or symlink libraries."
pubDate: 2027-01-01
tags:
  - ether
  - torbox
  - debrid
  - plex
  - jellyfin
  - ubuntu
  - unraid
  - docker-compose
  - nvenc
category: guides
partners:
  - id: torbox
    why: "Ether needs at least one debrid account during setup; TorBox is the worked example with a disclosed referral link."
---

## Verdict

**[Ether](https://github.com/braedonsaunders/ether)** is a single server that speaks **Plex, Jellyfin, Emby, Silo, Stremio, WebDAV, and IPTV** protocols while streaming from **your TorBox (or other debrid) account** and indexers on play—no Sonarr download queue, no rclone mount, no symlink folder for Plex to scan. Plan **one evening**: Docker install, owner wizard at `/ether/`, TorBox API key plus one indexer, then point Plex clients at Ether instead of (or beside) Plex Media Server.

This complements the [**Decypharr + TorBox + *arr guide**](/guides/decypharr-torbox-arr-streaming/) (traditional symlinks on Unraid). Pick Ether for **press-play catalogue**; pick Decypharr when you want **Radarr/Sonarr** owning files on disk.

**Upstream docs:** [Ether README](https://github.com/braedonsaunders/ether) · [NAS / homelab templates](https://github.com/braedonsaunders/ether/tree/main/packaging/community) · [Install guide](https://github.com/braedonsaunders/ether/blob/main/docs/install.md)

**TorBox referral (disclosed):** [dipolar.cc/go/torbox](/go/torbox/) — Homelab Fix may receive bonus days when you start a paid TorBox plan; terms are on TorBox’s site. See [disclosure](/disclosure/).

## Prerequisites

1. **Docker** on the host (Unraid 6.12+ or Ubuntu 22.04+ with NVIDIA Container Toolkit if you want hardware transcode).
2. **TorBox** account and **API key** from the TorBox dashboard.
3. **At least one indexer**: Torznab/Newznab URL, **Prowlarr** import, or a **Stremio** stream addon URL (tracker indexers can be added later inside Ether).
4. **Ports:** Ether defaults to **TCP 32400** (Plex protocol + owner UI). If **Plex Media Server** already uses 32400, set **`ETHER_PORT`** (example **32450**) before first start.
5. **Host networking (Linux):** Preferred for Plex **GDM LAN discovery** and UDP **32410–32414**. Bridge mode works but clients may need manual server URLs.

| Path (Unraid) | Path (Ubuntu example) | Role |
| --- | --- | --- |
| `/mnt/user/appdata/ether/config` | `/var/lib/ether` or `/DATA/AppData/ether/config` | Database, settings, credentials |
| `/mnt/user/appdata/ether/cache` | `/var/cache/ether` or `/DATA/AppData/ether/cache` | Segment cache (pick preset in wizard) |

Official image: `ghcr.io/braedonsaunders/ether:latest` (pin a digest or `:latest` tag in production).

## Step 1 — Finish the owner wizard

1. Open **`http://<host-ip>:<ETHER_PORT>/ether/`** (default port **32400** unless you changed it).
2. Choose language and **which apps** to enable (turn **Plex** on if Plex clients are your goal).
3. Create a **local Ether owner** account (12+ character password) or **sign in with Plex** to claim the server.
4. **Sources:** add **TorBox** (paste API key).
5. **Indexers:** Prowlarr sync, Torznab/Newznab, or Stremio addon—at least one.
6. **Cache preset:** *Everyday* (~32 GiB) on an SSD is a sensible default; pass-through (0 GiB) works if you only direct-play cached debrid streams.

The **TMDB catalogue** appears in Ether’s UI after metadata sync; nothing is copied to your array until someone presses **Play**.

## Step 2 — Plex clients

Ether is **its own** Plex-compatible server—not a library folder inside existing Plex Media Server.

1. On Apple TV, phone, or browser, open the **Plex** app.
2. You should see Ether on the LAN (host networking helps). If not, add **`http://<host-ip>:<ETHER_PORT>`** manually.
3. Browse and play. Remote Plex streaming still follows Plex’s own rules (Plex Pass / Remote Watch Pass when away from home).

**Alongside local Plex:** You can keep Plex on **32400** and Ether on **32450**; households often migrate viewers to Ether over time and retire the old symlink stack.

---

## Unraid install

Homelab Fix follows the site rule: **Community Applications / template first**, compose in the appendix.

### Option A — User template (recommended)

1. Download **[unraid.xml](https://raw.githubusercontent.com/braedonsaunders/ether/main/packaging/community/unraid.xml)** from the Ether repo.
2. Copy it to **`/boot/config/plugins/dockerMan/templates-user/my-ether.xml`** on your flash share (create `templates-user` if missing).
3. Unraid **Docker → Add Container → Template:** pick **Ether** (or **Private** / user templates depending on version).
4. Set paths:
   - **Configuration** → `/mnt/user/appdata/ether/config` (cache-pool SSD recommended).
   - **Cache** → `/mnt/user/appdata/ether/cache`.
5. **Network type:** **Host** (template default). Reserve **32400** TCP and **32410–32414** UDP on the host; stop conflicting Plex if both bind 32400, or add variable **`ETHER_PORT=32450`** in the template’s extra parameters / environment (see [Ether install FAQ](https://github.com/braedonsaunders/ether/blob/main/docs/install.md)—do **not** add `ETHER_PORT` as a published port mapping when using host mode).
6. **PUID / PGID:** template defaults **99:100** (`nobody:users`) match typical Unraid shares.
7. **Optional hybrid library:** map a **read-only** media share (e.g. `/mnt/user/media:/media:ro`) and add `/media` under **Library → Libraries** in Ether after setup.
8. Apply and start. Web UI: **`http://<tower-ip>:32400/ether/`** (or your `ETHER_PORT`).

### Option B — Docker Compose Manager

Use the **Appendix — Compose stack** below with paths under `/mnt/user/appdata/ether/`. Point Compose Manager at `compose.yaml` on a cache-pool SSD dataset.

### Unraid + NVIDIA transcode

Ether probes **NVENC** when `libnvidia-encode` is visible inside the container.

1. Install **NVIDIA Driver** plugin and **NVIDIA Container Toolkit** (same pattern as other GPU containers on Tower-class boxes).
2. In the Ether template or compose, pass **one** GPU and include **`video`** in driver capabilities—see appendix **GPU (multi-card hosts)**.
3. In Ether: **Streaming → Playback** → hardware acceleration should report **NVENC** after a transcode test. **System load** shows GPU utilization during playback.

Ether does **not** use RTX Video Super Resolution; that requires Turing-or-newer and is off by default upstream.

---

## Ubuntu Server install

Tested pattern: **Ubuntu Server** with Docker Engine, **host networking**, and optional **NVIDIA Container Toolkit** for NVENC.

### 1. Directories and ownership

```bash
sudo mkdir -p /var/lib/ether/config /var/lib/ether/cache
# Replace with your deploy user UID/GID (example 1000:1000)
sudo chown -R "$USER:$USER" /var/lib/ether
```

On **CasaOS / ZimaOS**, prefer **`/DATA/AppData/ether/{config,cache}`** and match **PUID/PGID** to the CasaOS user (often **999**).

### 2. Compose file

Save **`/var/lib/ether/docker-compose.yml`** (adjust paths, timezone, and port):

```yaml
services:
  ether:
    image: ghcr.io/braedonsaunders/ether:latest
    container_name: ether
    network_mode: host
    restart: unless-stopped
    environment:
      ETHER_DATA_DIR: /config
      ETHER_PORT: "32450"   # omit or use 32400 if Plex is not on this host
      TZ: America/New_York
      PUID: "1000"
      PGID: "1000"
    volumes:
      - /var/lib/ether/config:/config
      - /var/lib/ether/cache:/cache
    stop_grace_period: 30s
```

**Plex already on 32400?** Keep **`ETHER_PORT=32450`** (or any free port). Open **`http://<ip>:32450/ether/`**.

### 3. Start

```bash
cd /var/lib/ether
docker compose pull
docker compose up -d
docker logs -f ether   # wait for "Ether is running" / healthy healthcheck
```

### 4. CasaOS compose validator

Some CasaOS builds **reject** the Compose `gpus:` key. Install with **CLI compose** on the host (as above), or use a template without `gpus:` and add GPU env vars only on hosts where you manage NVIDIA manually.

### 5. NVIDIA on Ubuntu (optional)

When the host has **multiple GPUs** (example: RTX for LLMs + **Quadro P1000** for transcode), pin Ether to the transcode card only:

```yaml
    environment:
      NVIDIA_VISIBLE_DEVICES: "0"   # nvidia-smi index of the transcode GPU
      NVIDIA_DRIVER_CAPABILITIES: "compute,video,utility"
    gpus:
      - device_ids: ["0"]
        capabilities: [gpu]
```

Without **`video`** in `NVIDIA_DRIVER_CAPABILITIES`, Ether often falls back to **CPU** transcode (`hwaccel=none` in logs) even when `/dev/nvidia0` exists.

Verify inside the container:

```bash
docker exec ether nvidia-smi -L
docker logs ether 2>&1 | grep "transcoder ready"
# expect hwaccel=nvenc when encode libs are mounted
```

---

## TorBox-only quick checklist

| Step | Where |
| --- | --- |
| API key saved | Ether **Sources → Debrid → TorBox** |
| Indexer returning results | **Sources → Indexers** (test search) |
| Quality profile sane | **Streaming → Releases → Profiles** |
| Plex enabled | **Connect → Apps → Plex** |
| Clients pointed at Ether | Plex app → correct server IP:port |

Playback pulls **cached** torrents from TorBox when available; uncached grabs depend on your TorBox plan and indexer quality—same class of ops issues as [Decypharr + TorBox](/guides/decypharr-torbox-arr-streaming/) slot limits.

## Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `bind: address already in use` on 32400 | Plex Media Server (or old Ether) on same port | Set `ETHER_PORT`; update Plex client URL |
| Plex shows empty / “Checking…” forever | Wizard incomplete or no indexer | Finish **Sources**; test indexer query in Ether |
| Transcode stutters, CPU at 100% | NVENC not active | Add `NVIDIA_DRIVER_CAPABILITIES=compute,video,utility`; recreate container |
| CasaOS install fails on `gpus` | Validator schema | Deploy with host `docker compose`, not CasaOS custom YAML |
| Stremio addon won’t install on phones | Stremio requires **HTTPS** | Use Tailscale HTTPS, `plex.direct`, or reverse proxy ([Ether FAQ](https://github.com/braedonsaunders/ether/blob/main/README.md)) |

## Appendix — Unraid / Linux compose stack

Canonical upstream file: [packaging/community/compose.yaml](https://github.com/braedonsaunders/ether/blob/main/packaging/community/compose.yaml). Unraid paths shown:

```yaml
services:
  ether:
    image: ghcr.io/braedonsaunders/ether:latest
    container_name: ether
    network_mode: host
    restart: unless-stopped
    environment:
      ETHER_DATA_DIR: /config
      TZ: America/New_York
      PUID: "99"
      PGID: "100"
      # ETHER_PORT: "32450"
    volumes:
      - /mnt/user/appdata/ether/config:/config
      - /mnt/user/appdata/ether/cache:/cache
      # - /mnt/user/media:/media:ro
    stop_grace_period: 30s
```

Deploy from the stack directory:

```bash
docker compose up -d
```

## Appendix — GPU (multi-card hosts)

```yaml
    environment:
      NVIDIA_VISIBLE_DEVICES: "0"
      NVIDIA_DRIVER_CAPABILITIES: "compute,video,utility"
    gpus:
      - device_ids: ["0"]
        capabilities: [gpu]
```

Use `nvidia-smi` on the **host** to pick the index for your low-power transcode card so a gaming or inference GPU stays free for other workloads.

## Related guides

- [Decypharr + TorBox + Sonarr/Radarr on Unraid](/guides/decypharr-torbox-arr-streaming/) — symlink *arr workflow
- [Unraid media center (VPN torrent path)](/guides/unraid-media-center-plex-arr-vpn/) — when you are not on debrid