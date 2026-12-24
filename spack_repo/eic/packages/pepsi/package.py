# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import math
import re

from spack_repo.builtin.build_systems.makefile import MakefilePackage

from spack.package import *


class Pepsi(MakefilePackage):
    """PEPSI (Polarised Electron Proton Scattering Interactions)
    is a Monte Carlo generator for polarised deep inelastic
    scattering (pDIS)."""

    homepage = "https://github.com/eic/pepsi"
    url = "https://github.com/eic/pepsi"
    list_url = "https://github.com/eic/pepsi/releases"
    git = "https://github.com/eic/pepsi.git"

    tags = ["eic"]

    version("master", branch="master")
    version("2019-10-29", commit="5f88ccd6542daabf917672eb26fc7d6d2e5893cd")

    # c and cxx: the compiler wrapper that links needs them
    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("fortran", type="build")

    # pdflib (mclibs), mathlib, and packlib with kernlib
    depends_on("nanocernlib")
    # PEPSI's own RLU (gmc_random.f) takes the place of the library's
    depends_on("jetset74")

    def patch(self):
        # JETSET 7.4 comes from jetset74, which is built from this file. Its BLOCK DATA
        # LUDATA is kept as an object of the programs: nothing refers to it, so the
        # linker would not take it from a library
        jetset = join_path("pepsi", "jetseten.F")
        keep = False
        with open(jetset, errors="replace") as f, open("ludata.F", "w") as out:
            for line in f:
                if line.strip().startswith("BLOCK DATA LUDATA"):
                    keep = True
                if keep:
                    out.write(line)
                    if line.strip() == "END":
                        break
        force_remove(jetset)
        filter_file("gmc_random.o", "gmc_random.o ludata.o", "Makefile", string=True)
        filter_file(
            "-L/cern64/pro/lib -lpdflib804 -lmathlib -lkernlib -lpacklib_noshift",
            " ".join(
                [
                    self.spec["jetset74"].libs.ld_flags,
                    "-L" + self.spec["nanocernlib"].prefix.lib,
                    "-lnanocernlib_mclibs -lnanocernlib_mathlib -lnanocernlib_packlib",
                ]
            ),
            "Makefile",
            string=True,
        )
        # the ar of macOS has no modifier f (GNU: truncate member names)
        filter_file("ar rcf", "ar rc", "Makefile", string=True)
        filter_file("-g -m64", "-g -std=legacy -fallow-argument-mismatch", "Makefile")

    def setup_build_environment(self, env):
        env.set("EICDIRECTORY", self.spec.prefix)

    def install(self, spec, prefix):
        mkdirp(prefix.bin)
        make()
        make("install")
        install_tree("pdf/", join_path(prefix.share, "pdf"))
        install_tree("STEER-FILES/", join_path(prefix.share, "STEER-FILES"))

    def test_unpolarised_dis(self):
        """generate 200 events with a steering file of the installation"""
        # PEPSI reads its parton distributions from pdf/ in the working directory
        symlink(join_path(self.prefix.share, "pdf"), "pdf")
        steering = join_path(
            self.prefix.share, "STEER-FILES", "input.data_noradcor.eic.unpol.5x50"
        )
        with open(steering, errors="replace") as f:
            lines = f.readlines()
        # line 4: number of events, and of events to print
        lines[3] = "200,100\n"
        with open("steer", "w") as f:
            f.writelines(lines)

        pepsi = which(self.prefix.bin.pepsieRHICnoRAD, required=True)
        out = pepsi(input="steer", output=str, error=str)

        assert re.search(r"Total Number of generated events +200\b", out), "not all events"
        match = re.search(r"total cross section in pb from MC simulation +(\S+)", out)
        assert match, "no total cross section in the output"
        cross_section = float(match.group(1))
        assert math.isfinite(cross_section) and cross_section > 0, match.group(0)
