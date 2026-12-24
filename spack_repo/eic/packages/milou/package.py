# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class Milou(Package):
    """MILOU is a Monte Carlo generator for deeply virtual
    Compton scattering (DVCS)."""

    homepage = "https://gitlab.com/eic/mceg/milou"
    git = "https://gitlab.com/eic/mceg/milou.git"

    tags = ["eic"]

    version("master", branch="master")
    version("2022-06-29", commit="278a9f97d3e642413b736d0aa005733fe68fc6a4")

    # JETSET 7.4, which CERNLIB used to provide as libjetset74
    resource(
        name="pepsi",
        git="https://github.com/eic/pepsi.git",
        commit="5f88ccd6542daabf917672eb26fc7d6d2e5893cd",
        destination="jetset",
    )

    # c and cxx: the compiler wrapper that links needs them
    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("fortran", type="build")

    # packlib (HBOOK, FFREAD, ZEBRA), mathlib and kernlib
    depends_on("nanocernlib")

    # sources of the Makefile, and calc_kinem2_fixed.f, which it leaves out
    # although fdvcs.f calls it
    sources = (
        "gdvcs", "benno_code", "bsinit", "calc_kinem2", "calc_kinem2_fixed", "calcphirb",
        "smear", "decdel", "deceta", "decnst", "decpi0", "decrho", "define_reso", "dmy",
        "dvcs_end", "dvcs_ini", "f2allm", "fdvcs", "filllujet", "forpaw", "fragpj",
        "gener_evt", "kc_free", "lorenb8", "mcdvcsv1", "pdgcode_reso", "pxmass", "qed_isr",
        "rambo", "ranbw", "readsteer", "rotations", "splitp", "h1stuff", "ludata", "print_asc",
    )  # fmt: skip

    def install(self, spec, prefix):
        fc = Executable(self.compiler.fc)
        flags = [
            "-O2", "-g", "-fno-automatic", "-fdollar-ok", "-fno-backslash", "-finit-local-zero",
            "-fno-second-underscore", "-std=legacy", "-fallow-argument-mismatch", "-w",
        ]  # fmt: skip

        # BASES 5.1 as a library: MILOU's own bsinit.f takes the place of the library's
        bases = []
        for source in sorted(find("bases51", "*.f", recursive=False)):
            obj = source[:-2] + ".o"
            fc("-c", *flags, "-o", obj, source)
            bases.append(obj)
        which("ar", required=True)("rc", "libbases.a", *bases)

        # JETSET 7.4 without its BLOCK DATA LUDATA, which MILOU brings itself (ludata.f)
        jetset = find("jetset", "jetseten.F")[0]
        keep = True
        with open(jetset, errors="replace") as f, open("jetset74.F", "w") as out:
            for line in f:
                if line.strip().startswith("BLOCK DATA LUDATA"):
                    keep = False
                if keep:
                    out.write(line)
                elif line.strip() == "END":
                    keep = True

        # JETSET's random numbers, which the JETSET source leaves to the program
        with open("rlu.f", "w") as out:
            out.write(
                "      FUNCTION RLU(IDUMMY)\n"
                "  100 RLU=RNDM(IDUMMY)\n"
                "      IF(RLU.LE.0.0.OR.RLU.GE.1.0) GOTO 100\n"
                "      RETURN\n"
                "      END\n"
            )

        objects = []
        for source in [name + ".f" for name in self.sources] + ["jetset74.F", "rlu.f"]:
            obj = source.rsplit(".", 1)[0] + ".o"
            fc("-c", *flags, "-o", obj, source)
            objects.append(obj)

        mkdirp(prefix.bin)
        fc(
            "-o", join_path(prefix.bin, "milou"), *objects, "libbases.a",
            "-L" + spec["nanocernlib"].prefix.lib,
            "-lnanocernlib_packlib", "-lnanocernlib_mathlib",
        )  # fmt: skip

        # amplitude tables and steering cards: MILOU reads both from the working directory
        mkdirp(prefix.share.milou)
        for table in find(".", "*.dat", recursive=False):
            install(table, prefix.share.milou)
        for card in find(".", "dvcs.steer*", recursive=False):
            install(card, prefix.share.milou)
