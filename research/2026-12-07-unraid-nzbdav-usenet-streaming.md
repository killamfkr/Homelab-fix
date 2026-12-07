# Research brief: Unraid NZBDAV + usenet streaming stack

**Date:** 2026-12-07  
**Scout:** Rory (browser + prior forum sweep; no `.env.reddit`)  
**Recommended format:** Monetized how-to guide — **Unraid CA-first** (Docker templates + Unraid paths), appendix for optional compose; partner callout **Eweka** (NNTP; pending affiliate URL in `partners.ts`)

## Topic

Self-hosters want a **zero-local-storage** usenet path into Plex/Jellyfin: NZBDAV as SABnzbd-compatible API + WebDAV virtual filesystem, with Sonarr/Radarr importing **symlinks** instead of pulling full releases through the mount.

## Pain points (forum signal)

| Pain | What people say | Guide opportunity |
| --- | --- | --- |
| **Sonarr/Radarr “imported” but library empty** | Unraid user: nzbdav completes, Sonarr logs a move from `/mnt/nzbdav/completed-symlinks/` but series folder stays empty ([r/selfhosted NzbDAV thread](https://www.reddit.com/r/selfhosted/comments/1ogaagy/)) | Document **completed-symlinks** path, remote path mapping, and Unraid share layout |
| **Whole release downloads (TB blow-up)** | Root folder on rclone mount → copy not symlink ([r/selfhosted help thread](https://www.reddit.com/r/selfhosted/comments/1ufx5wg/)) | “Root folders off the mount” rule + **rclone `--links`** (v1.70.3+) |
| **`.rclonelink` not treated as media** | Radarr refuses imports until links are real symlinks ([same thread](https://www.reddit.com/r/selfhosted/comments/1ogaagy/)) | Unraid: rclone plugin or user script; verify with `ls -la` on array path |
| **Plex metadata / scan bandwidth** | Fear that Plex scanning WebDAV pulls entire files | Separate Plex library instance or scan schedules; note streaming vs download clients |
| **Provider + indexer cost confusion** | Stack compared to debrid pricing (~$30/yr provider + indexers) ([r/StremioAddons VPS write-up](https://www.reddit.com/r/StremioAddons/comments/1pqf2fk/)) | Honest cost table vs TorBox/debrid guide |
| **NNTP account setup** | Every stack needs a usenet provider before NZBDAV matters | **Eweka** callout via `PartnerCallout` when `PUBLIC_EWEKA_PARTNER_URL` live; until then CTA `/go/eweka/` with pending note |

## Unraid CA-first install outline (for Devon)

1. **Shares:** `appdata/nzbdav`, optional `downloads/usenet` only for debugging (not library root on mount).
2. **NZBDAV:** CA or `docker run` template — expose SAB API port; connect NNTP (Eweka or user’s provider).
3. **rclone:** Mount nzbdav WebDAV to host path (e.g. `/mnt/user/nzbdav`) with `--links` and matching **PUID/PGID**.
4. **\*arr:** Existing Prowlarr/Sonarr/Radarr from [media center guide](/guides/unraid-media-center-plex-arr-vpn/) — add NZBDAV as **download client** (SABnzbd type).
5. **Paths:** Library roots on normal user shares; remote path mapping from container to host nzbdav mount.
6. **Plex:** Library points at symlinked paths on array; link [reverse proxy](/guides/homelab-reverse-proxy-docker/) if exposing remotely.

## Recommended title angles (SEO)

- “Unraid NZBDAV: Stream Usenet to Plex Without Filling the Array”
- “NZBDAV on Unraid — Sonarr Imports That Don’t Download the Whole Release”

## Source URLs

- https://www.reddit.com/r/selfhosted/comments/1ogaagy/nzbdav_infinite_plex_library_with_usenet_streaming/
- https://www.reddit.com/r/selfhosted/comments/1mejsdh/nzbdav_infinite_plex_library_w_usenet_streaming/
- https://www.reddit.com/r/selfhosted/comments/1ufx5wg/help_with_nzbdav_its_downloading_the_entire_files/
- https://www.reddit.com/r/StremioAddons/comments/1pqf2fk/selfhosting_aiostreams_nzbdav_nzbhydra2_on_a_vps/
- https://github.com/nzbdav-dev/nzbdav
- Internal: `/guides/unraid-media-center-plex-arr-vpn/`, `/guides/homelab-reverse-proxy-docker/`

## Partner / disclosure

- **Eweka** — `src/data/partners.ts` (`eweka`); build-time URL from `PUBLIC_EWEKA_PARTNER_URL` (Curt pending).
- Site disclosure: https://dipolar.cc/disclosure/

## Outreach (72h after publish)

Target threads listed in `tasks/2026-12-07-traffic-outreach-targets.md` (post-launch section). Lead with symlink/root-folder fix before linking.