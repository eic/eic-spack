# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import re

from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class Jetset74(Package):
    """JETSET 7.4, the Lund Monte Carlo for jet fragmentation and e+e-
    physics, as the static library libjetset74 that CERNLIB used to
    provide. The source is the copy in PEPSI. As with CERNLIB's library,
    a program that does not bring its own BLOCK DATA LUDATA has to
    declare it EXTERNAL for the linker to take it from the library."""

    homepage = "https://github.com/eic/pepsi"
    git = "https://github.com/eic/pepsi.git"

    tags = ["eic"]

    version("7.4", commit="5f88ccd6542daabf917672eb26fc7d6d2e5893cd")

    depends_on("fortran", type="build")

    test_requires_compiler = True

    def install(self, spec, prefix):
        fc = Executable(self.compiler.fc)
        # -ffp-contract=off: with fused multiply-add (x86_64_v3 and later, aarch64) JETSET
        # does not terminate; LUTEST, which the stand-alone test runs, hangs
        flags = [
            "-O2", "-g", "-fPIC", "-fno-automatic", "-std=legacy", "-w", "-ffp-contract=off",
        ]  # fmt: skip

        with open(join_path("pepsi", "jetseten.F"), errors="replace") as f:
            source = f.read()
        # PEPSI renames JETSET's random number generator and brings its own RLU
        source = source.replace("BSRLU", "RLU")

        # one object per program unit, as in CERNLIB's library, so that a program
        # can bring its own BLOCK DATA LUDATA or RLU
        unit_name = re.compile(r"^ +(?:SUBROUTINE|FUNCTION|BLOCK DATA) +(\w+)", re.MULTILINE)
        objects = []
        unit = []
        mkdirp("units")
        for line in source.splitlines():
            unit.append(line)
            if line[:1] == " " and line.strip() == "END":
                text = "\n".join(unit) + "\n"
                name = unit_name.search(text).group(1).lower()
                with open(join_path("units", name + ".F"), "w") as out:
                    out.write(text)
                obj = join_path("units", name + ".o")
                fc("-c", *flags, "-o", obj, join_path("units", name + ".F"))
                objects.append(obj)
                unit = []

        mkdirp(prefix.lib)
        which("ar", required=True)("rc", join_path(prefix.lib, "libjetset74.a"), *objects)

    @property
    def libs(self):
        return find_libraries("libjetset74", self.prefix.lib, shared=False)

    def test_lutest(self):
        """run LUTEST, the self-test that JETSET brings"""
        with open("lutest.f", "w") as f:
            f.write("      PROGRAM MAIN\n      CALL LUTEST(1)\n      END\n")
        # nothing refers to BLOCK DATA LUDATA: ask the linker for it
        ludata = "_ludata_" if self.spec.satisfies("platform=darwin") else "ludata_"
        fc = Executable(self.compiler.fc)
        fc("-o", "lutest", "lutest.f", "-Wl,-u," + ludata, *self.libs.ld_flags.split())
        out = which("./lutest", required=True)(output=str, error=str, timeout=120)
        assert "End result of LUTEST: no errors detected." in out
