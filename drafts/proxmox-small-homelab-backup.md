---
title: "Proxmox Backup for a Single-Node Homelab: PBS, What to Skip, and /etc/pve"
description: "Protect VMs and LXCs on a one-box Proxmox setup with Proxmox Backup Server on separate hardware, a host-config safety net, and rsync for multi-terabyte media—not one giant PBS job."
pubDate: 2026-12-07
tags:
  - proxmox
  - pbs
  - proxmox-backup-server
  - homelab
  - single-node
  - lxc
  - vm
  - disaster-recovery
  - rsync
category: guides
---

## Verdict

For a **single Proxmox VE node** running Home Assistant, *arr stacks, and Plex, the homelab forum consensus is: run **Proxmox Backup Server (PBS) on a second machine** (mini PC, old laptop, or spare NUC), back up **VMs and LXCs you would hate to rebuild**, **exclude multi-terabyte bind-mounted media** from PBS, and **archive `/etc/pve` weekly** because PBS never backs up the hypervisor definition layer. Local `vzdump` to `local` is fine for oops-rollback on the same disk, not for “the N100 died.” Budget an evening for PBS install plus one tested restore; after that, nightly jobs are mostly hands-off.

Forum threads that drove this guide: [single-node fear](https://www.reddit.com/r/homelab/comments/1ja9mbs/proxmox_backup_and_restore/), [PBS overkill for small stacks](https://www.reddit.com/r/homelab/comments/1ugye1f/back_up_proxmox_is_pbs_overkill_for_a_small/), [Plex + 6TB bind mounts](https://www.reddit.com/r/homelab/comments/1q3hfca/proxmox_backups/), [PBS on same node](https://www.reddit.com/r/homelab/comments/1q3uqzz/how_to_backup_proxmox_vms/).

![Backup tier decision flowchart for single-node Proxmox](/images/guides/proxmox-backup/fig-01-decision-flowchart.svg)

## Prerequisites

1. **Proxmox VE 8.x** on one physical node (ZFS or LVM-thin — both work with PBS).
2. **Second device** for PBS: another mini PC with a USB 3 HDD, internal SSD used only for backups, or NFS mount from a NAS **dedicated to backup data** (not the only copy of your media library).
3. **LAN IPs** planned: example PVE `192.168.1.10`, PBS `192.168.1.50`, gateway DNS stable.
4. **Time sync** (`systemd-timesyncd` or NTP) on both sides — certificate and job scheduling behave badly when clocks drift.
5. **Guest inventory**: list VMIDs, which use **bind mounts** for large data, and which you need up first after disaster (HA, Pi-hole, reverse proxy).

Know your maintenance window: first snapshot backup of a 100 GB VM can take a while on 1 GbE; incremental runs shrink sharply.

## What you are actually protecting

Homelab posts often mix three layers. Treat them separately or restores look “successful” but Plex is empty.

| Layer | Examples | Tool |
| --- | --- | --- |
| **Guest virtual disks** | HA OS image, Pi-hole LXC rootfs, Ubuntu Docker VM | PBS (preferred) or `vzdump` |
| **Host-mounted data paths** | `/mnt/tank/media`, Immich upload dir on ZFS | `rsync`, `restic`, NAS replication — **not** PBS |
| **Hypervisor config** | VM definitions, networks, storage IDs in `/etc/pve` | **Manual tar** + off-box copy |

![Three protection layers: guest disks, bind mounts, and /etc/pve](/images/guides/proxmox-backup/fig-03-protection-layers.svg)

**Bind-mount gotcha:** A Plex LXC with `mp0: /mnt/media,mp=/data` stores movies on the **host** path. PBS backs up the CT disk image, not those terabytes on `mp0` unless you deliberately put media on a virtual disk inside the guest (usually a bad idea at TB scale).

## Choose your tier

![Tier comparison: vzdump, dedicated PBS, same-node PBS, rsync](/images/guides/proxmox-backup/fig-07-tier-comparison.svg)

| Tier | When it fits | Caveat |
| --- | --- | --- |
| **`vzdump` → `local`** | Same-disk rollback before you patch something risky | Dies with the PVE disk; no incremental history |
| **PBS on dedicated box** | Default for “new Proxmox, scared of total loss” threads | Needs second machine + disk |
| **PBS as VM/LXC on PVE** | No spare hardware yet | **Chicken-and-egg:** host death takes PBS with it |
| **Rsync/restic for media** | Libraries you can re-rip but do not want to | Complements PBS; does not replace guest backups |

![PVE to PBS topology with separate hardware and parallel media rsync](/images/guides/proxmox-backup/fig-02-topology.svg)

**Recommendation:** Dedicated PBS if you can afford a second low-power box; same-node PBS only as a temporary stepping stone, with the PBS datastore on **external USB** at minimum.

### Quick local tier (`vzdump`) — optional safety net

Before PBS exists, you can snapshot one guest to local storage:

```bash
vzdump 110 --storage local --mode snapshot --compress zstd --notes-template '{{guestname}}'
```

Files land under `/var/lib/vz/dump/` (or your configured dump dir). Rotate manually — this is **not** a retention policy.

## Install Proxmox Backup Server

Use the official **Proxmox Backup Server** ISO from [Proxmox downloads](https://www.proxmox.com/en/downloads) (not the VE ISO).

1. Write the ISO to USB, boot the spare machine, install like Proxmox (ext4 or ZFS on the backup disk).
2. Set a **static IP** on the PBS host (example `192.168.1.50/24`).
3. Open the PBS UI: `https://192.168.1.50:8007`
4. **Datastore:** `Datastore` → **Add Datastore** → name it `backups` on a disk with room for **all guest disks combined × retention** (rule of thumb: 2–3× used guest storage for incremental headroom).
5. **Service user (don’t use root for PVE forever):** `Configuration` → **Access Control** → **Users** → Add user `backup@pbs`. Under **Permissions**, grant **DatastoreAdmin** (or `Datastore.Backup` + restore roles as needed) on datastore `backups`.
6. **API token (recommended for PVE):** while logged in as `backup@pbs`, `Configuration` → **Access Control** → **API Tokens** → Add token `pve-token`, enable **Privilege Separation**, assign the same datastore permissions.
7. Note the **server fingerprint** from the PBS dashboard (needed once when PVE connects).

Match major versions when possible: **PVE 8.x → PBS 3.x**. One minor release skew is common; if backup jobs fail with auth or feature errors, upgrade PBS first, then PVE.

## Connect Proxmox VE to PBS

On the **PVE** node:

![Add Proxmox Backup Server storage in the Datacenter UI](/images/guides/proxmox-backup/fig-04-pve-storage-pbs.svg)

1. `Datacenter` → **Storage** → **Add** → **Proxmox Backup Server**.
2. Set:
   - **ID:** `pbs-homelab`
   - **Server:** `192.168.1.50`
   - **Datastore:** `backups`
   - **Username:** `backup@pbs`
   - **Password** or paste **API token secret** (`token-id` + secret if using separated token)
   - **Fingerprint:** from PBS UI
3. Click **Add**, then confirm the row shows **active**.

CLI sanity check on PVE:

```bash
pvesm status | grep pbs-homelab
```

## Tag guests and schedule backup jobs

Avoid **Backup all** on a media-heavy node. Use tags.

**Tag guests:**

```bash
# LXC examples — replace VMIDs with yours
pct set 110 -tags pbs-backup          # Pi-hole
pct set 120 -tags no-pbs,large-media  # Plex CT — tiny rootfs, huge bind mounts
qm set 101 -tags pbs-backup           # Home Assistant VM
```

**Create the job** (`Datacenter` → **Backup** → **Add**):

![Backup job settings, tags, and exclusions](/images/guides/proxmox-backup/fig-05-backup-job-tags.svg)

| Field | Suggested value |
| --- | --- |
| **Storage** | `pbs-homelab` |
| **Schedule** | daily `02:00` |
| **Selection mode** | Include — pick tagged guests or explicitly list VMIDs |
| **Mode** | `Snapshot` (needs working guest tools / compatible storage) |
| **Compression** | `zstd` |
| **Retention** | `keep-last=7`, `keep-weekly=4`, `keep-monthly=3` (tune to disk size) |

**Exclude** CT `120` (Plex) from the nightly job if the only valuable piece is replacable container config — back up **small appdata** via PBS only if you tag a slim helper CT, and run **rsync for `/mnt/media`** separately.

**One-off test before trusting cron:**

```bash
vzdump 110 --storage pbs-homelab --mode snapshot --compress zstd
```

Watch `Datacenter` → **Tasks** for errors. First run is the longest.

## Host config safety net (`/etc/pve`)

PBS backs up **guests**. It does **not** replace reinstalling the Proxmox **host** or recreating storage bridges, VLAN tags, and VM config files that live in the Proxmox cluster filesystem.

On the **PVE host shell**, create a script:

```bash
mkdir -p /root/scripts /root/pve-config-backups
cat > /root/scripts/backup-pve-config.sh <<'EOF'
#!/bin/bash
set -euo pipefail
DEST=/root/pve-config-backups
mkdir -p "$DEST"
STAMP=$(date +%Y%m%d-%H%M)
HOST=$(hostname -s)
tar -czf "$DEST/pve-${HOST}-${STAMP}.tar.gz" \
  /etc/pve \
  /etc/network/interfaces \
  /etc/interfaces.d \
  /etc/hosts \
  /etc/resolv.conf \
  /etc/fstab 2>/dev/null || true
# Keep newest 14 archives locally
ls -1t "$DEST"/pve-${HOST}-*.tar.gz | tail -n +15 | xargs -r rm -f
echo "Wrote $DEST/pve-${HOST}-${STAMP}.tar.gz"
EOF
chmod +x /root/scripts/backup-pve-config.sh
```

Run weekly (cron on the **host**, not inside an LXC):

```bash
(crontab -l 2>/dev/null; echo "15 3 * * 0 /root/scripts/backup-pve-config.sh") | crontab -
```

**Copy tarballs off the node** — `scp` to PBS, sync to NAS, or rclone to cloud. Untar on a fresh install **after** Proxmox is reinstalled and the node re-joins itself as a single-node cluster; restore **only** what you understand (VM configs yes, blind network overwrite no).

Community pattern for automation-heavy sites: keep the same files in **git** (Ansible, Terraform, or a private repo mirroring `/etc/pve`). The tarball is the homelab-minimal version of that discipline.

## Large media (Plex, Immich, torrent archives)

Do **not** route multi-terabyte libraries through PBS unless they live on virtual disks you intentionally sized — forum threads agree PBS is for **recoverable guests**, not immutable media lakes.

Example **rsync** from PVE host to NAS (dry-run first):

```bash
rsync -avhn --delete /mnt/tank/media/ backup@192.168.1.20:/volume1/proxmox-media/
# Remove 'n' after you verify the file list looks right
rsync -avh --delete /mnt/tank/media/ backup@192.168.1.20:/volume1/proxmox-media/
```

Optional: **restic** or **Borg** to Backblaze B2 for off-site **files only** — same separation principle as rsync. PBS and file backup are parallel lanes.

## Test restore (non-negotiable)

![Test restore workflow to isolated VMID](/images/guides/proxmox-backup/fig-06-restore-test.svg)

Quarterly at minimum:

1. In PBS **Content** view, pick yesterday’s backup of a **small LXC** (Pi-hole is ideal).
2. **Restore** to a **new VMID** (example `1110`) on a **lab bridge** (`vmbr1`) without your production IP.
3. Start the CT, prove DNS or HTTP works, write down **elapsed minutes**.
4. Destroy the test VMID.

GUI path on PVE: `Datacenter` → **Backup** → select `pbs-homelab` → **Restore**. Prefer the wizard over raw `proxmox-backup-client` until you are comfortable — fewer ways to restore to the wrong path.

**Pass criteria:** you did it without re-reading the manual; you know which VMIDs are in the job; your newest `/etc/pve` tarball is less than a week old.

## Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Backup task fails immediately, TLS error | Clock skew or wrong fingerprint | Fix NTP; re-add storage with correct fingerprint |
| `snapshot mode` fails | Guest agent missing / busy disk | Use `stop` mode for that one guest, or install qemu-guest-agent |
| PBS UI shows space full | Retention too long for disk | Tighten keep-* rules; move datastore to larger disk |
| PBS errors after PVE upgrade | Version skew | Upgrade PBS to match PVE major, or n-1 supported pair per [Proxmox compatibility](https://pve.proxmox.com/wiki) |
| “Successful” backup but empty Plex | Bind mounts | rsync media path; PBS only covers CT rootfs |
| Restore slow on 1 GbE | Large full backup first restore | Expect hours once; test with small LXC to learn timing |

**Same-node PBS failure mode:** power supply kills the only chassis — you lose production **and** backups. External USB on the PBS VM helps only if the disk was not on the dead controller; separate hardware avoids the story entirely.

**Remote access:** If you test restores from off-LAN, use **Tailscale** on the PBS management interface — do **not** port-forward `:8007` to the internet.

## Common pitfalls (from the brief)

1. **Assuming PBS = “everything on Proxmox.”** It does not back up `/etc/pve` or bind-mounted terabytes by default.
2. **PBS VM on the only node** as the sole disaster plan — forums treat this as training wheels, not DR.
3. **Never testing restore** — measure time once so “HA is down” panic has a number attached.
4. **One retention policy for 5 GB LXCs and 400 GB VMs** — tune per job or split jobs.
5. **Backing up Plex CT including 6 TB “because it’s one container”** — exclude and rsync the library.

## Related reading

- Complements the Unraid media-stack guide on Homelab Fix — many readers run Plex on Unraid **or** Proxmox bind mounts; backup split is the same idea.
- Upcoming guides in this publication queue: reverse-proxy Docker, Tailscale subnet router on Proxmox, NUT shutdown — pair those with PBS once guests restore cleanly.