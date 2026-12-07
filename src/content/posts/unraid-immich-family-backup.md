---
title: "Unraid Immich for Family Photos: CA Setup, iPhone Backup, and Postgres-Safe Restore"
description: "Install Immich from SpaceInvaderOne Community Applications templates, onboard multiple iPhones, back up database dumps and photo libraries without corrupting Postgres, and run a quarterly restore drill."
pubDate: 2026-12-07
tags:
  - unraid
  - immich
  - postgres
  - family-photos
  - iphone
  - backup
  - appdata-backup
  - restic
  - community-applications
category: guides
---

## Verdict

For **several iPhones backing up to one Unraid box**, install **Immich from Community Applications (CA)** using **SpaceInvaderOne’s `PostgreSQL_Immich` + Immich templates**—not a hand-rolled compose stack on day one. Let Immich handle **nightly database dumps** into your photo library path, copy the whole **`UPLOAD_LOCATION`** offsite with **Restic or Backrest**, and **never rsync live Postgres files** while the database container runs. Budget one evening for templates and first phone pairing; backup tuning is another hour once uploads work.

**Forum threads this answers:**

- [Best way to backup iPhone into Unraid](https://www.reddit.com/r/unRAID/comments/1ccgafm/what_is_the_best_way_to_backup_iphone_into_unraid/) — Immich vs SMB/Nextcloud for multiple people
- [Immich backup with Compose + Appdata Backup](https://www.reddit.com/r/unRAID/comments/1n0ras6/immich_back_up_compose_method/) — syncing SQL dumps with photo files
- [Immich database backups on Unraid](https://www.reddit.com/r/unRAID/comments/1ibhg23/immich_database_backups_with_unraid/) — CA template vs compose; **pg_dump or stop Postgres** before raw appdata copies
- [Simplify ZFS + Duplicacy + Backblaze stacks](https://www.reddit.com/r/unRAID/comments/1qhn9kc/best_simplified_backup_zfsmirrored_drivestruenas/) — separate **local rollback** from **one encrypted offsite** job

If this guide solves your thread, feel free to link it back on Reddit so the next search finds a CA-first path.

![Family Immich stack on Unraid with offsite backup](/images/guides/unraid-immich-family-backup/fig-01-family-stack.svg)

## Why Immich (and not only a share)

| Approach | Family fit |
| --- | --- |
| **SMB / WebDAV folder** | Simple, but no timeline, face grouping, or per-user libraries |
| **Nextcloud Photos** | Solid sync; gallery UX and mobile backup are heavier than Immich for “camera roll” use |
| **Immich** | Multiple accounts, official **iOS/Android** apps, Google-Photos-like timeline; metadata lives in **Postgres** (backup matters) |

This guide is **photos only**—not your Plex/*arr stack ([Unraid media center guide](/guides/unraid-media-center-plex-arr-vpn/) covers that pipeline).

## Prerequisites

1. Unraid **6.12+** with **Docker** and **Community Applications** installed.
2. **Cache pool** with enough SSD for Postgres and recent uploads; **mirrored cache** is worth it when photos are precious.
3. Shares planned before install:

| Path | Role |
| --- | --- |
| `/mnt/user/photos/immich` | **UPLOAD_LOCATION** — originals, thumbnails, and `backups/` SQL dumps |
| `/mnt/user/appdata/postgresql_immich` | Postgres data (SpaceInvaderOne default) |
| `/mnt/user/appdata/immich` | Immich application data |

4. **LAN URL** for phones: `http://192.168.x.x:2283` on Wi‑Fi, or HTTPS via your reverse proxy (optional).
5. **PUID `99` / PGID `100`** (`nobody:users`) on CA templates unless your array uses a dedicated owner—keep one pair across containers.

![Share layout: cache appdata vs photos library](/images/guides/unraid-immich-family-backup/fig-02-share-layout.svg)

## Install via Community Applications

**Install order matters:** database first, Immich second, web wizard third.

![CA install order for PostgreSQL_Immich and Immich](/images/guides/unraid-immich-family-backup/fig-03-ca-install-order.svg)

### 1. PostgreSQL_Immich

1. **Apps** → search **`PostgreSQL_Immich`** (SpaceInvaderOne repository).
2. **Install** with defaults unless you already use `postgres`/`postgres` elsewhere:
   - **POSTGRES_DB / USER / PASSWORD** — note values; Immich must match.
   - **Port** — template maps host **5433** → container 5432 (avoids clashing with other Postgres apps).
   - **Appdata** — `/mnt/user/appdata/postgresql_immich`.
3. Start the container and confirm it stays **healthy** in the Docker tab.

Template uses **pgvecto-rs** (required for Immich vector search). If Immich upgrade release notes demand a newer pgvecto image, update the **image tag** on this container per [SpaceInvaderOne’s Immich install walkthrough](https://www.youtube.com/watch?v=LtNWxxM5Mzg) and the [Immich production compose](https://github.com/immich-app/immich/blob/main/docker/docker-compose.yml) database service tag—do not blindly `latest` the DB container.

### 2. Immich

1. **Apps** → search **`Immich`** → SpaceInvaderOne (or another CA template that points at the official `ghcr.io/immich-app/immich-server` image family).
2. Set database variables to reach the Postgres container:
   - **DB_HOSTNAME** — `postgresql_immich` (your Postgres **container name**)
   - **DB_PORT** — `5433` (host port from the template)
   - **DB_USERNAME / DB_PASSWORD / DB_DATABASE_NAME** — match Postgres template
3. **Library / upload path** — map to `/mnt/user/photos/immich` (same path inside and outside, or consistent container mount to that host folder). This is your **`UPLOAD_LOCATION`**.
4. **Redis** — enable the template’s **built-in Redis Docker Mod** if offered, so you skip a third container.
5. **Web UI** — `http://<tower-ip>:2283`.

### 3. First-run wizard

1. Create the **admin** account (you—not shared with kids).
2. Confirm storage shows your library path with free space.
3. Under **Administration → Settings → Database Dump Settings**, leave defaults on first pass: **daily dump**, **keep 14** (per [Immich backup docs](https://docs.immich.app/administration/backup-and-restore/)).
4. Trigger a test dump: **Administration → Job Queues → Create job → Create Database Dump → Confirm**.
5. On the host, verify a file appears:

```bash
ls -lt /mnt/user/photos/immich/backups/
```

You should see `immich-db-backup-*.sql.gz`. Dumps contain **metadata only**—not your JPEGs.

## Storage and mover policy

**Hot path:** Recent uploads benefit from cache-speed disks if `photos` is cache-enabled. **Bulk library** can sit on the array; use Unraid **mover** on a schedule once the share grows into terabytes.

**Do not** point **Appdata Backup** at the raw Postgres directory on a live container—r/unRAID threads report **corrupted databases** after copying `postgresql_immich` data while Postgres was running. Your authoritative DB safety net is:

1. Immich’s **scheduled `.sql.gz` dumps** in `UPLOAD_LOCATION/backups/`, and/or  
2. **`pg_dump` via `docker exec`** while Postgres is online (see below).

Appdata Backup is still useful for **Immich config** and **compose/plugin folders** if you stop containers in order (next section).

## Onboard multiple iPhones

One **Immich user per person**—not one shared login for four phones.

![Multi-iPhone onboarding flow](/images/guides/unraid-immich-family-backup/fig-04-ios-onboarding.svg)

1. **Administration → User Management → Create user** for each family member (email + password).
2. On each phone: install **Immich** from the App Store → **Server URL** → sign in as that user.
3. Enable **Backup** in the app; set **Wi‑Fi only** if mobile data is costly.
4. Optional: **Partner sharing** and **shared albums** in the web UI for events; uploads still land under each user’s library namespace.
5. For HTTPS off-LAN, put Immich behind your reverse proxy and use that hostname in the app—background upload needs a reachable URL.

**Pass check:** upload one test photo from two accounts; both appear in the web UI under the correct user within a few minutes on Wi‑Fi.

## Backup strategy (two parts)

![Database dumps plus filesystem offsite copy](/images/guides/unraid-immich-family-backup/fig-05-backup-two-layers.svg)

### Layer A — Database (metadata)

**Primary (recommended):** Immich automatic dumps.

| Setting | Default | Where |
| --- | --- | --- |
| Schedule | Daily **02:00** | Administration → Settings → **Database Dump Settings** |
| Retention | **14** files | same |
| Files | `immich-db-backup-*.sql.gz` | `<UPLOAD_LOCATION>/backups/` |

**Manual before big changes:**

```bash
# Optional CLI — replace container and database names if you changed CA defaults
docker exec postgresql_immich pg_dump --clean --if-exists --dbname=immich --username=postgres \
  | gzip --rsyncable > /mnt/user/photos/immich/backups/manual-$(date +%F).sql.gz
```

Use the **database name** from your Immich env (`immich` is common on SpaceInvaderOne templates).

### Layer B — Photo files (bytes)

Immich does **not** ship offsite backup. Back up **`UPLOAD_LOCATION`**—at minimum `library/`, `upload/`, `profile/`, and `backups/` ([Immich filesystem guidance](https://docs.immich.app/administration/backup-and-restore/#filesystem)).

**Unraid-friendly tool:** install **Backrest** from CA (Restic GUI) or run **Restic** on a schedule from User Scripts:

- **Repository:** Backblaze B2, Wasabi, or SSH to a relative’s NAS.
- **Source:** `/mnt/user/photos/immich`
- **When:** weekly after the 02:00 dump window so DB and files align.

![Simple backup timeline](/images/guides/unraid-immich-family-backup/fig-06-backup-timeline.svg)

### Appdata Backup plugin (stop order)

If you include Immich in **CA Appdata Backup** (or similar):

1. **Stop** Immich (all Immich-related containers).
2. **Stop** `postgresql_immich`.
3. Run the backup job.
4. **Start** `postgresql_immich`, then Immich.

If you already copy **`backups/*.sql.gz`** and the photo tree offsite, you can **exclude** `postgresql_immich` from plugin backups entirely and avoid stop-order drama.

### Simplify overlapping jobs

Many homelab threads stack **ZFS snapshots**, **Duplicacy**, and **cloud sync** on the same shares. A cleaner split:

| Job | Purpose |
| --- | --- |
| **ZFS snapshot** (if array is ZFS) | Fast “oops I deleted an album” rollback on the tower |
| **One Restic/Backrest repo** | Encrypted **offsite** copy of `photos/immich` |
| **Immich SQL dumps** | Point-in-time **metadata** inside `backups/` |

You do not need three different cloud tools writing the same library.

## Restore drill

Do this on a **quarterly** calendar reminder—untested backups are wishful thinking.

![Restore drill workflow](/images/guides/unraid-immich-family-backup/fig-07-restore-drill.svg)

**GUI path (preferred):**

1. Restore files: `restic restore latest --target /mnt/user/photos/immich-restore` (or your tool’s equivalent).
2. Point a **test** Immich install at that path (or swap shares during maintenance).
3. **Administration → Maintenance → Restore database backup** → pick the dump from the backup night → **Restore**.
4. Log in on a test phone; open an album and check **Settings → Server Stats** asset counts.

**CLI path** (when Maintenance UI is broken):

```bash
# Stop Immich app containers first; keep postgresql_immich running
gunzip -c /mnt/user/photos/immich/backups/immich-db-backup-YYYYMMDD*.sql.gz \
  | docker exec -i postgresql_immich psql -U postgres -d immich
```

Immich creates an automatic **restore-point** snapshot before GUI restores fail—check Maintenance if a restore aborts.

**Pass criteria:** you completed the steps without re-reading Immich docs; you know the age of your newest offsite snapshot; at least one `.sql.gz` is **older than today** (proves retention works).

## Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Immich won’t start after upgrade | DB image / pgvecto mismatch | Align `PostgreSQL_Immich` tag with Immich release notes; restore from last good `.sql.gz` |
| Empty timeline after “restore” | Files without matching DB dump night | Restore **both** from same backup set; check dump timestamp vs Restic snapshot ID |
| Postgres won’t start after appdata copy | Live files copied mid-write | Delete broken DB path; restore from `.sql.gz` only |
| iPhone “server unreachable” | Hairpin NAT / HTTP blocked | Use LAN IP on Wi‑Fi; HTTPS + valid cert for cellular |
| Duplicate uploads | Reinstalled app without “already backed up” | Normal once; Immich dedupes by asset hash |
| No **Database Dump Settings** in UI | Renamed in newer Immich | Use **Job Queues → Create Database Dump** ([Immich discussion](https://github.com/immich-app/immich/discussions/27816)) |

## Common pitfalls (from forum evidence)

1. **Treating compose as the only “serious” install** on Unraid when CA templates already encode pgvecto and ports ([1ibhg23](https://www.reddit.com/r/unRAID/comments/1ibhg23/immich_database_backups_with_unraid/)).
2. **Appdata Backup including Postgres data** without stopping the container ([1n0ras6](https://www.reddit.com/r/unRAID/comments/1n0ras6/immich_back_up_compose_method/)).
3. **One SMB folder for all phones** instead of per-user Immich accounts ([1ccgafm](https://www.reddit.com/r/unRAID/comments/1ccgafm/what_is_the_best_way_to_backup_iphone_into_unraid/)).
4. **Backing up photos but not dumps** (or dumps but not `library/`).
5. **Never testing restore** until a disk dies.

## Appendix: Docker Compose (optional)

Curt’s default on Unraid is **CA templates first**. Use compose when you want Immich’s upstream `docker-compose.yml` in git—e.g. **Docker Compose Manager** plugin and the community steps in [Immich’s Unraid doc](https://github.com/immich-app/immich/blob/main/docs/docs/install/unraid.md). You still need **pgvecto-rs** Postgres, a dedicated **`UPLOAD_LOCATION`** on `/mnt/user/…`, and the same **dump + Restic** backup split; only the install UI changes.

## Related reading

- [Immich administration: backup and restore](https://docs.immich.app/administration/backup-and-restore/)
- Homelab Fix [reverse proxy guide](/guides/homelab-reverse-proxy-docker/) — HTTPS for `photos.yourdomain` without exposing Unraid :2283 to the open internet
- Homelab Fix [Proxmox backup guide](/guides/proxmox-small-homelab-backup/) — same **metadata vs bind-mount** split if you later move Immich to a VM