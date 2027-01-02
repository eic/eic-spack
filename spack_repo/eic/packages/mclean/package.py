# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import json
import os
from typing import NamedTuple

from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class LakePackage(NamedTuple):
    """An entry of lake-manifest.json: a Lake dependency at its resolved revision."""

    name: str
    url: str
    rev: str
    sha256: str
    input_rev: str
    scope: str = ""
    config_file: str = "lakefile.toml"
    inherited: bool = True


class Mclean(Package):
    """McLean is an event generator for deep inelastic scattering, written in
    Lean 4 and built on the formalized physics of EpsilonEridani. It writes
    events in the HepMC3 format."""

    homepage = "https://eic.github.io/McLean/"
    git = "https://github.com/eic/McLean.git"

    maintainers("wdconinc")

    tags = ["eic"]

    license("Apache-2.0", checked_by="wdconinc")

    # no releases yet: the versions are the dates of commits on main
    version("2027-01-02", commit="0b5b75cfec01b59d49b460c3f6197f4a44bff2f3")

    # The Lake dependencies. McLean requires the main branch of EpsilonEridani and
    # has no lake-manifest.json: these are the revisions that `lake update` resolves
    # at the commit of each version, in the order of the lake-manifest.json it writes.
    # They are resources, since Lake clones them during the build otherwise.
    # The executable imports EpsilonEridani, mathlib and the dependencies of mathlib
    # only, but Lake loads the configuration of every package of the workspace.
    lake_packages = {
        "2027-01-02": [
            LakePackage(
                "EpsilonEridani",
                "https://github.com/eic/EpsilonEridani",
                "3722a443371a2ab64dfcb194b94e59ce79aec8fd",
                "44d7c49a8ce53eae3bade1b50ddd69287f32c0e495896fc5872e9c862a47902a",
                input_rev="main",
                inherited=False,
            ),
            LakePackage(
                "mathlib",
                "https://github.com/leanprover-community/mathlib4",
                "58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf",
                "6934b4a6f870518678bfad3f3e31ad2c503ae27046b30e0ef27716bac869b3aa",
                input_rev="master",
                config_file="lakefile.lean",
            ),
            LakePackage(
                "PhyslibFrontier",
                "https://github.com/physlib-community/PhyslibFrontier_mirror",
                "825fb698b1181c1366dd0f8fadaec15d203dca2a",
                "f31c2152899767901a60809191ab8b749b1a5d17d0c1d33acb3b09bd765fb305",
                input_rev="main",
            ),
            LakePackage(
                "TauCeti",
                "https://github.com/TauCetiProject/TauCeti",
                "a02847bdf0813dc023556012e50e2688e974750e",
                "650fe32b37fbc5a79c6863a1a30147c807a5a067113d9c3db26ef1b6a21b2699",
                input_rev="main",
            ),
            LakePackage(
                "Physlib",
                "https://github.com/leanprover-community/physlib",
                "c791c6d9212001e896df1cc27697fc266762c8fc",
                "0ae49c0e2c471648ca8295ec95ab9f83cd743a5faff7ccdf7864fd2d55486fc1",
                input_rev="master",
            ),
            LakePackage(
                "plausible",
                "https://github.com/leanprover-community/plausible",
                "a8bf4891aaf66ddc65658bd750547a9bf92d24e9",
                "480b62979b1c22db75e4fe603cdc41e62d8ca648a8f0a52d1463e6bfcaba515c",
                input_rev="main",
                scope="leanprover-community",
            ),
            LakePackage(
                "LeanSearchClient",
                "https://github.com/leanprover-community/LeanSearchClient",
                "bb1df0f7eae8bd95584b37b5f6bd33c6440d2e3c",
                "bf8b884639e4da7e26824e27f74bfefa0192c9ca21a8ff8e26997af0cc4d391b",
                input_rev="main",
                scope="leanprover-community",
            ),
            LakePackage(
                "importGraph",
                "https://github.com/leanprover-community/import-graph",
                "f0ec96a5dd1e6b3bc30b24b8d4a8654f44400fb4",
                "d7e7556d08911778480d7ce8d142c83ffdcc21d28576a73da14a1530975731be",
                input_rev="main",
                scope="leanprover-community",
            ),
            # the tags of ProofWidgets4 hold the built JavaScript of the widgets
            LakePackage(
                "proofwidgets",
                "https://github.com/leanprover-community/ProofWidgets4",
                "b73b2425e20b658d63cd5ae2ed30be6348834470",
                "cf0054d56581cc4c800e21b1b3835566d3d3ca371404eaf73d378882838f7ecc",
                input_rev="main",
                scope="leanprover-community",
                config_file="lakefile.lean",
            ),
            LakePackage(
                "aesop",
                "https://github.com/leanprover-community/aesop",
                "ca855b22e68cfea2e5c1c10cc7df40ed293e1cc2",
                "1b45e193bc9fe6187d0d1e6a109e0e08fac24e4c5267502909a17ce28616c4f9",
                input_rev="master",
                scope="leanprover-community",
            ),
            LakePackage(
                "Qq",
                "https://github.com/leanprover-community/quote4",
                "18f91fdfbd847b5caa9f53cab0431d61a070bb7e",
                "dfd9bb253e718ac420b03f4b0eccc8dea2ac2b2b6406c78c7766ec1399363501",
                input_rev="master",
                scope="leanprover-community",
            ),
            LakePackage(
                "batteries",
                "https://github.com/leanprover-community/batteries",
                "18769424d1fbdc9c879be31a1c59d2f3aa5622b1",
                "86e01592294b3700f6c35155ad08c8ac79f52f4c93c46cb5d34326862c6d6a7b",
                input_rev="main",
                scope="leanprover-community",
            ),
            LakePackage(
                "Cli",
                "https://github.com/leanprover/lean4-cli",
                "34f029c3662d55f9d83b8231c636030769aaa555",
                "e693ae8eb24e270391b3fe9f2c49e2ed3a718be1750b1e8c1b6bd1a6ac5e83af",
                input_rev="v4.37.0",
                scope="leanprover",
            ),
        ]
    }

    for _version, _packages in lake_packages.items():
        for _package in _packages:
            resource(
                name=_package.name,
                url=f"{_package.url}/archive/{_package.rev}.tar.gz",
                sha256=_package.sha256,
                destination=join_path(".lake", "packages"),
                placement=_package.name,
                when=f"@{_version}",
            )

    depends_on("c", type="build")

    # lean-toolchain: the dependencies are for this release of Lean as well
    depends_on("lean4@4.37.1", type="build", when="@2027-01-02")

    # The runtime of Lean is linked statically, its dependencies are not:
    # without these, mclean has no RPATH for the libraries that lean4 is built with
    depends_on("gmp", type="link", when="^lean4+gmp")
    depends_on("libuv", type="link")
    depends_on("openssl", type="link")

    # scripts/check_events.py
    depends_on("python@3.9:", type="test")

    def setup_build_environment(self, env: EnvironmentModifications) -> None:
        env.set("LEAN_NUM_THREADS", str(make_jobs))
        # do not ask Reservoir for build caches of the dependencies
        env.set("LAKE_NO_CACHE", "1")

    def lake(self, *args, **kwargs):
        # The entries of lake-overrides.json replace those of lake-manifest.json:
        # Lake takes the dependencies from the resources, and does not run git
        lake = which("lake", required=True)
        return lake("--packages=lake-overrides.json", *args, **kwargs)

    def write_lake_manifest(self):
        """Write the lake-manifest.json of `lake update`, and the overrides that
        point Lake to the resources in .lake/packages."""
        if os.path.exists("lake-manifest.json"):
            raise InstallError("McLean has a lake-manifest.json: take the revisions from it")

        def entry(p, **kwargs):
            return {
                "scope": p.scope,
                "name": p.name,
                "manifestFile": "lake-manifest.json",
                "inherited": p.inherited,
                "configFile": p.config_file,
                **kwargs,
            }

        packages = self.lake_packages[str(self.version)]
        manifest = {
            "version": "1.3.0",
            "packagesDir": ".lake/packages",
            "packages": [
                entry(p, type="git", url=p.url, subDir=None, rev=p.rev, inputRev=p.input_rev)
                for p in packages
            ],
            "name": "McLean",
            "lakeDir": ".lake",
            "fixedToolchain": False,
        }
        overrides = {
            "schemaVersion": "1.3.0",
            "packages": [
                entry(p, type="path", dir=join_path(".lake", "packages", p.name)) for p in packages
            ],
        }
        with open("lake-manifest.json", "w") as f:
            json.dump(manifest, f, indent=1)
        with open("lake-overrides.json", "w") as f:
            json.dump(overrides, f, indent=1)

    def install(self, spec, prefix):
        self.write_lake_manifest()
        # compiles the modules that the executable imports, about a sixth of mathlib
        self.lake("build", "mclean")
        mkdirp(prefix.bin)
        install(join_path(".lake", "build", "bin", "mclean"), prefix.bin)

    @run_after("install")
    @on_package_attributes(run_tests=True)
    def check(self):
        """the checks of the CI of McLean: every module of the library, the axioms
        it uses, and the events of the demonstration run"""
        self.lake("build")
        self.lake("exe", "axioms")
        self.lake("exe", "module-system")
        self.generate("--events", "2000", "--seed", "42", "--shower")
        python = which("python3", required=True)
        check_events = join_path("scripts", "check_events.py")
        python(check_events, "events.hepmc3", "--events", "2000", "--q2min", "1.0")

    def generate(self, *args):
        """run mclean in the working directory, return its performance summary"""
        mclean = which(self.prefix.bin.mclean, required=True)
        mclean(*args, "--output", "events.hepmc3", "--perf-output", "perf.json")
        with open("perf.json") as f:
            return json.load(f)

    def test_mclean(self):
        """generate events with the defaults of the beams"""
        perf = self.generate("--events", "100", "--seed", "1")
        assert perf["eventsProduced"] == 100, "events missing in the summary of mclean"
        with open("events.hepmc3") as f:
            lines = f.read().splitlines()
        assert lines[0].startswith("HepMC::Version"), "no header of HepMC3"
        assert len([line for line in lines if line.startswith("E ")]) == 100
