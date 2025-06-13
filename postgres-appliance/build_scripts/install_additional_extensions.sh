#!/bin/bash

set -ex

if [ "$DEMO" == "true" ]; then
    exit 0
fi

sed -i 's/http/https/g' /etc/apt/sources.list.d/pgdg.list
apt update
apt install -y python3-requests

# or install openjdk-11-jre-headless (some extension's dependency) fails with:
#26 72.97 update-alternatives: error: error creating symbolic link '/usr/share/man/man1/java.1.gz.dpkg-tmp': No such file or directory
#26 72.97 dpkg: error processing package openjdk-11-jre-headless:arm64 (--configure):
mkdir -p /usr/share/man/man1

for version in $DEB_PG_SUPPORTED_VERSIONS; do
    packages=$(python3 read_stackgres_extensions.py "$version")
    # shellcheck disable=SC2086
    apt install -y $packages
done

apt clean
rm -rf /var/lib/apt/lists/*
