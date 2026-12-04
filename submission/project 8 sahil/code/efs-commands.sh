#!/usr/bin/env bash
# Reference for the lab, not an execution transcript. Run on the appropriate instance.
set -euo pipefail
fs="${EFS_ID:-fs-08dc7bbe8f657d7e4}"
region="${AWS_REGION:-us-east-1}"
case "${1:-}" in
  install) sudo dnf install -y amazon-efs-utils; rpm -q amazon-efs-utils;;
  mount-tls) sudo mkdir -p /mnt/shared; sudo mount -t efs -o tls "$fs:/" /mnt/shared;;
  mount-nfs) # Direct NFS is not TLS encrypted. Prefer mount-tls when available.
    sudo mkdir -p /mnt/shared
    sudo mount -t nfs4 -o nfsvers=4.1,rsize=1048576,wsize=1048576,hard,timeo=600,retrans=2,noresvport "$fs.efs.$region.amazonaws.com:/" /mnt/shared;;
  diagnose) getent hosts "$fs.efs.$region.amazonaws.com"; timeout 5 bash -c 'echo > /dev/tcp/$1/2049' _ "$fs.efs.$region.amazonaws.com";;
  verify) hostname; mountpoint /mnt/shared; findmnt /mnt/shared; df -hT /mnt/shared;;
  write-a) mountpoint -q /mnt/shared; hostname; printf '%s\n' 'CS4037 Group 02 - Shared Media Storage' 'Created by Instance A' | sudo tee /mnt/shared/shared-media.txt; sha256sum /mnt/shared/shared-media.txt;;
  read) mountpoint -q /mnt/shared; hostname; cat /mnt/shared/shared-media.txt; sha256sum /mnt/shared/shared-media.txt;;
  write-b) mountpoint -q /mnt/shared; hostname; echo 'Modified by Instance B' | sudo tee -a /mnt/shared/shared-media.txt; cat /mnt/shared/shared-media.txt;;
  *) echo 'Usage: bash efs-commands.sh install|mount-tls|mount-nfs|diagnose|verify|write-a|read|write-b'; exit 2;;
esac
