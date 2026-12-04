#!/usr/bin/env bash
# Reference commands, not an AWS deployment script. Run blocks on the appropriate EC2 instance.
# Never format a volume unless you have verified its ID and that it is new/empty.
set -euo pipefail
case "${1:-}" in
  inspect) lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINTS,SERIAL; ;;
  original)
    dev="${2:?Supply the verified new empty data-volume device}"
    lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINTS,SERIAL "$dev"
    sudo file -s "$dev"
    echo 'If the volume is new and empty, manually run mkfs.ext4 on the verified device before mounting.'
    echo 'This script intentionally does not format any device.'
    sudo mkdir -p /mnt/media-data
    sudo mount "$dev" /mnt/media-data
    mountpoint -q /mnt/media-data
    hostname
    printf '%s\n' 'CS4037 Group 02 - Original Media Data' 'Created on Instance A' | sudo tee /mnt/media-data/data.txt
    sha256sum /mnt/media-data/data.txt
    df -hT /mnt/media-data
    sync
    sudo umount /mnt/media-data
    echo 'Create snapshot in EC2 console; wait until completed; create a new volume in the other AZ.'
    ;;
  restored)
    dev="${2:?Supply the verified restored volume device}"
    lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINTS,SERIAL "$dev"
    sudo mkdir -p /mnt/restored-data
    sudo mount -o ro "$dev" /mnt/restored-data
    mountpoint -q /mnt/restored-data
    hostname; df -hT /mnt/restored-data
    cat /mnt/restored-data/data.txt
    sha256sum /mnt/restored-data/data.txt
    ;;
  *) echo 'Usage: bash ebs-commands.sh inspect | original DEVICE | restored DEVICE'; exit 2;;
esac
