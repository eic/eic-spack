# Copyright 2013-2026 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import csv
import fnmatch
import hashlib
import os
import shutil
import tarfile
import urllib.request

from spack_repo.builtin.build_systems.bundle import BundlePackage

from spack.package import *


class SartreTables(BundlePackage):
    """Pre-computed amplitude lookup tables for the Sartre event generator.

    The tables are downloaded at install time from the table server of the
    Sartre authors and unpacked into ``<prefix>/tables/<A>/<model>/<pid>/``,
    the layout Sartre expects below ``$SARTRE_DIR/tables``. Install ``sartre
    +tables`` to have them linked into the Sartre installation."""

    homepage = "https://github.com/tobiastoll/sartre"

    #: Server from which the archives listed in tables.index are downloaded
    table_server = "https://rhig.physics.yale.edu/~ullrich/sartre-tables"

    maintainers("wdconinc")

    tags = ["eic"]

    # The table server is not versioned: the version is the date of the
    # tableIndex.csv of which tables.index is a snapshot (with checksums).
    version("2026.10.21")

    phases = ["install"]

    variant(
        "tables",
        description=(
            "Table sets to install: all, default, none, or a comma-separated list of names or "
            "glob patterns matched against <system>-<model>-<particle>-<parameter set> of the "
            "non-UPC table sets, e.g. tables=ep-*-*-KMW,eAu-bSat-phi-KMW"
        ),
        multi=True,
        default="default",
    )
    variant("upc", default=False, description="Also install all UPC table sets")

    #: p and Au, bSat and bNonSat, rho, phi and J/psi, parameter set KMW
    default_tables = tuple(
        f"{system}-{model}-{particle}-KMW"
        for system in ("ep", "eAu")
        for model in ("bSat", "bNonSat")
        for particle in ("rho", "phi", "jpsi")
    )

    def available_tables(self):
        """Rows of tables.index, with the name of the table set under 'name'."""
        index = join_path(os.path.dirname(__file__), "tables.index")
        with open(index, newline="") as f:
            rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
        for row in rows:
            row["name"] = "-".join(
                row[key] for key in ("system", "model", "particle", "parameter_set")
            )
            row["upc"] = row["upc"].lower() == "true"
        return rows

    def resolve_tables(self, requested, upc=False):
        """Rows of the table sets selected by the values of the variants."""
        available = self.available_tables()
        non_upc = [row for row in available if not row["upc"]]
        patterns = []
        for value in requested:
            patterns.extend(self.default_tables if value == "default" else [value])

        resolved = []
        for pattern in patterns:
            if pattern == "none":
                continue
            matches = [
                row
                for row in non_upc
                if pattern == "all" or fnmatch.fnmatchcase(row["name"], pattern)
            ]
            if not matches:
                names = " ".join(row["name"] for row in non_upc)
                raise InstallError(
                    f"tables={pattern} does not match any table set. Available: {names}"
                )
            resolved.extend(row for row in matches if row not in resolved)
        if upc:
            resolved.extend(row for row in available if row["upc"])
        return resolved

    def fetch_archive(self, row, path):
        """Download the archive of a table set and verify its size and checksum."""
        url = f"{self.table_server}/{row['archive']}"
        tty.msg(f"Fetching {url}")
        sha256 = hashlib.sha256()
        size = 0
        request = urllib.request.Request(url, headers={"User-Agent": "Spack"})
        with urllib.request.urlopen(request, timeout=120) as response, open(path, "wb") as f:
            for block in iter(lambda: response.read(1 << 20), b""):
                sha256.update(block)
                size += len(block)
                f.write(block)
        if size != int(row["size"]) or sha256.hexdigest() != row["sha256"]:
            raise InstallError(
                f"{url} does not match tables.index: expected {row['size']} bytes with sha256 "
                f"{row['sha256']}, got {size} bytes with sha256 {sha256.hexdigest()}. "
                "The archive was changed on the server or the download is incomplete."
            )

    def install(self, spec, prefix):
        rows = self.resolve_tables(spec.variants["tables"].value, spec.satisfies("+upc"))
        mkdirp(prefix.tables)
        installed = []
        for row in rows:
            archive = join_path(prefix.tables, row["archive"])
            self.fetch_archive(row, archive)
            with tarfile.open(archive, mode="r:gz") as tar:
                for member in tar.getmembers():
                    # <A>/<model>/<pid>/<table>.root, regular files only
                    parts = member.name.split("/")
                    if not member.isfile() or len(parts) != 4 or ".." in parts or not parts[0]:
                        raise InstallError(f"{row['archive']}: unexpected member {member.name}")
                    if parts[-1].startswith("._"):
                        # AppleDouble files of macOS, which Sartre would try to read as tables
                        continue
                    destination = join_path(prefix.tables, *parts)
                    if os.path.exists(destination):
                        raise InstallError(f"{row['archive']}: {member.name} already installed")
                    mkdirp(os.path.dirname(destination))
                    with tar.extractfile(member) as source, open(destination, "wb") as target:
                        shutil.copyfileobj(source, target)
                    installed.append((row["archive"], member.name))
            os.remove(archive)
        with open(join_path(prefix.tables, "installed.index"), "w") as f:
            f.writelines(f"{archive},{name}\n" for archive, name in installed)

    def test_tables(self):
        """check that the tables of every selected table set are installed"""
        with open(join_path(self.prefix.tables, "installed.index")) as f:
            installed = [line.strip().split(",") for line in f]
        expected = self.resolve_tables(
            self.spec.variants["tables"].value, self.spec.satisfies("+upc")
        )
        archives = {archive for archive, _ in installed}
        assert archives == {row["archive"] for row in expected}, "installed table sets differ"
        for _, name in installed:
            with open(join_path(self.prefix.tables, name), "rb") as f:
                assert f.read(4) == b"root", f"{name} is not a ROOT file"
