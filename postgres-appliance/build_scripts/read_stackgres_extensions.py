import requests
import csv
from dataclasses import dataclass
import sys


@dataclass
class Extension:
    name: str
    deb_ver: str
    deb_repo: str
    # the format is [postgresql-$v-postgis-3, postgresql-$v-postgis-3-scripts]
    deb_package: list[str]
    pg_ver: list[int]


def get_metadata():
    r = requests.get(
        "https://extensions.stackgres.io/postgres/repository/v2/index.json"
    )
    data = r.json()
    stackgres_extensions = set()
    for item in data["extensions"]:
        stackgres_extensions.add(item["name"])

    # print(stackgres_extensions)
    # print(len(stackgres_extensions))

    pigsty_extensions_name = set()
    pigsty_extensions: list[Extension] = []
    r_pigsty = requests.get(
        "https://raw.githubusercontent.com/pgsty/extension/refs/heads/main/data/extension.csv"
    )
    csvdata = r_pigsty.content.decode().splitlines()
    # print(len(csvdata))
    reader = csv.DictReader(csvdata)
    for row in reader:
        pigsty_extensions_name.add(row["name"])
        if row["deb_pkg"] == "":
            # skip extension without deb packages
            continue
        deb_pkg = row["deb_pkg"].split(" ")
        pg_ver = [int(x) for x in row["deb_pg"].strip("{}").split(",")]
        e = Extension(row["name"], row["deb_ver"], row["deb_repo"], deb_pkg, pg_ver)
        pigsty_extensions.append(e)

    # print(pigsty_extensions_name)
    # print(len(pigsty_extensions_name))

    # print(stackgres_extensions - pigsty_extensions_name)
    return pigsty_extensions


def generate_package_name(version: int):
    pigsty_extensions = get_metadata()
    package_names = set()
    for item in pigsty_extensions:
        if version not in item.pg_ver:
            continue
        for name in item.deb_package:
            actual_name = name.replace("$v", str(version))
            package_names.add(actual_name)

    # FIXME
    # https://github.com/hydradatabase/columnar/issues/154
    package_names.remove("postgresql-16-hydra")
    # 26 62.51 Unpacking postgresql-16-hunspell-pt-pt (1.0-1PIGSTY~jammy) ...
    # 26 62.51 dpkg: error processing archive /tmp/apt-dpkg-install-PbKFPt/163-postgresql-16-hunspell-pt-pt_1.0-1PIGSTY~jammy_arm64.deb (--unpack):
    # 26 62.51  trying to overwrite '/usr/share/postgresql/16/tsearch_data/portuguese.stop', which is also in package postgresql-16 16.9-1.pgdg22.04+1
    package_names.remove("postgresql-16-hunspell-pt-pt")
    # 26 71.70 Unpacking postgresql-16-timescaledb-tsl (2.20.0-9PIGSTY~jammy) ...
    # 26 71.70 dpkg: error processing archive /tmp/apt-dpkg-install-PbKFPt/357-postgresql-16-timescaledb-tsl_2.20.0-9PIGSTY~jammy_arm64.deb (--unpack):
    # 26 71.70  trying to overwrite '/usr/lib/postgresql/16/lib/timescaledb-2.20.0.so', which is also in package timescaledb-2-oss-postgresql-16 2.20.3~ubuntu22.04
    #
    # it seems like timescaledb already included in spilo
    package_names.remove("postgresql-16-timescaledb-tsl")
    return package_names


if __name__ == "__main__":
    r = generate_package_name(int(sys.argv[1]))
    print(" ".join(list(r)))
