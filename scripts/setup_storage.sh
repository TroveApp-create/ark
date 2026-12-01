#!/bin/bash
# Ark OS: put Ark's data (library, maps, vault, dictionary, Noah) on the big data drive.
# Runs as root at every boot, before Ark starts (ark-storage.service). Nothing to do by hand:
#   - picks the largest drive or partition that isn't the one the system runs from (32 GB or more),
#   - uses its existing filesystem as it is (ext4, exFAT, NTFS, btrfs, xfs) — files on it are kept,
#   - formats it (ext4, label ARKDATA) ONLY if the drive is brand new and completely blank,
#   - mounts it at /mnt/ark-drive and points /opt/ark/data at an "ark-data" folder on it,
#   - moves anything already downloaded to the internal disk onto the drive (once).
# With no drive attached, Ark keeps its data on the system disk. Log: journalctl -u ark-storage
set -u
DEST="${ARK_DEST:-/opt/ark}"
DATA="$DEST/data"
LOCAL="$DEST/data.local"
MNT="${ARK_MNT:-/mnt/ark-drive}"
ARK_USER="${ARK_USER:-ark}"
MIN=$((32 * 1000 * 1000 * 1000))

log() { echo "ark-storage: $*"; }
udevadm settle --timeout=30 2>/dev/null || true
sleep 2   # USB drives can take a moment to appear

# the disk the system runs from (never touched)
rootsrc=$(findmnt -no SOURCE / 2>/dev/null)
rootdisk=$(lsblk -no PKNAME "$rootsrc" 2>/dev/null | head -1)
[ -z "$rootdisk" ] && rootdisk=$(basename "$rootsrc" | sed 's/p\?[0-9]*$//')

best="" ; bestsize=0 ; bestfs=""
rows=$(lsblk -bnPo NAME,TYPE,SIZE,FSTYPE,PKNAME 2>/dev/null)
# disks that have partitions on them (from the same listing, so a disk is never mistaken for blank)
parents=" $(echo "$rows" | sed -n 's/.*TYPE="part".*PKNAME="\([^"]*\)".*/\1/p' | tr '\n' ' ') "
while read -r line; do
  [ -z "$line" ] && continue
  NAME="" TYPE="" SIZE=0 FSTYPE="" PKNAME=""
  eval "$line"   # NAME="sda1" TYPE="part" SIZE="1000204886016" FSTYPE="ext4" PKNAME="sda"
  dev="/dev/$NAME" ; fstype="$FSTYPE"
  [ "${SIZE:-0}" -lt "$MIN" ] && continue
  if [ "$TYPE" = "part" ]; then
    [ "$PKNAME" = "$rootdisk" ] && continue
    case "$fstype" in ext4|ext3|exfat|ntfs|btrfs|xfs) ;; *) continue ;; esac
  elif [ "$TYPE" = "disk" ]; then
    [ "$NAME" = "$rootdisk" ] && continue
    case "$parents" in *" $NAME "*) continue ;; esac                 # partitioned: its partitions are candidates
    if [ -z "$fstype" ]; then
      # blank only if nothing at all is recorded on it: no partition table, no filesystem, no signature
      [ -n "$(blkid -p "$dev" 2>/dev/null)" ] && continue
      [ -n "$(wipefs -n "$dev" 2>/dev/null | sed 1d)" ] && continue
      ls "/sys/class/block/$NAME/" 2>/dev/null | grep -q "^$NAME" && continue
      fstype="blank"
    else
      case "$fstype" in ext4|ext3|exfat|ntfs|btrfs|xfs) ;; *) continue ;; esac
    fi
  else
    continue
  fi
  if [ "$SIZE" -gt "$bestsize" ]; then best="$dev"; bestsize="$SIZE"; bestfs="$fstype"; fi
done <<< "$rows"

point_data_at() {   # make /opt/ark/data a link to $1, keeping what's already there
  target="$1"
  if [ -d "$DATA" ] && [ ! -L "$DATA" ]; then
    log "moving existing data from the system disk to $target"
    mkdir -p "$target"
    (cd "$DATA" && tar cf - .) | (cd "$target" && tar xkf - 2>/dev/null)   # k: never overwrite the drive's files
    rm -rf "$DATA"
  fi
  ln -sfn "$target" "$DATA"
}

if [ -z "$best" ]; then
  log "no data drive found; Ark keeps its data on the system disk"
  if [ -L "$DATA" ]; then mkdir -p "$LOCAL"; chown "$ARK_USER:" "$LOCAL" 2>/dev/null; ln -sfn "$LOCAL" "$DATA"; fi
  mkdir -p "$DATA" 2>/dev/null
  exit 0
fi

if [ "$bestfs" = "blank" ]; then
  log "formatting the new blank drive $best ($((bestsize / 1000000000)) GB) as ext4"
  mkfs.ext4 -F -q -L ARKDATA "$best" || { log "could not format $best"; exit 0; }
  bestfs=ext4
fi

mkdir -p "$MNT"
current=$(findmnt -no TARGET "$best" 2>/dev/null | head -1)
if [ -n "$current" ] && [ "$current" != "$MNT" ]; then
  umount "$current" 2>/dev/null || MNT="$current"   # desktop auto-mounted it; take it over if possible
fi
if ! mountpoint -q "$MNT"; then
  uid=$(id -u "$ARK_USER" 2>/dev/null || echo 1000); gid=$(id -g "$ARK_USER" 2>/dev/null || echo 1000)
  case "$bestfs" in
    exfat) mount -o "uid=$uid,gid=$gid,umask=022,noatime" "$best" "$MNT" ;;
    ntfs)  mount -t ntfs3 -o "uid=$uid,gid=$gid,umask=022,noatime" "$best" "$MNT" 2>/dev/null \
             || mount -o "uid=$uid,gid=$gid,umask=022" "$best" "$MNT" ;;
    *)     mount -o noatime "$best" "$MNT" ;;
  esac || { log "could not mount $best"; exit 0; }
fi
mkdir -p "$MNT/ark-data"
case "$bestfs" in ext*|btrfs|xfs) chown "$ARK_USER:" "$MNT/ark-data" ;; esac
# Everything already on the internal disk (from before the drive was added) moves over once.
[ -d "$LOCAL" ] && [ ! -L "$LOCAL" ] && (cd "$LOCAL" && tar cf - .) | (cd "$MNT/ark-data" && tar xkf - 2>/dev/null) && rm -rf "$LOCAL"
point_data_at "$MNT/ark-data"
case "$bestfs" in ext*|btrfs|xfs) chown -R "$ARK_USER:" "$MNT/ark-data" 2>/dev/null ;; esac
log "using $best ($bestfs, $((bestsize / 1000000000)) GB) for Ark's data at $MNT/ark-data"
exit 0
