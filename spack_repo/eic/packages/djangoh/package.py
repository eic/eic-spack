# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import math
import re

from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class Djangoh(Package):
    """DJANGOH simulates neutral and charged current deep inelastic
    lepton nucleon scattering with QED and electroweak radiative
    corrections: HERACLES for the lepton side, LEPTO and JETSET for
    the hadronic final state, SOPHIA for low hadronic masses."""

    homepage = "https://github.com/spiesber/DJANGOH"
    git = "https://github.com/spiesber/DJANGOH.git"

    tags = ["eic"]

    # the repository has no tags: one commit holds the main source file of each version
    version("4.6.22", commit="e356b847bcacf2f1596ac4ea42c677cef0614176")
    version("4.6.21", commit="e356b847bcacf2f1596ac4ea42c677cef0614176")
    version("4.6.20", commit="e356b847bcacf2f1596ac4ea42c677cef0614176")

    variant(
        "hepmc3",
        default=True,
        when="@4.6.22",
        description="Write the events in HepMC3 format (code word HEPMC3 of the steering card)",
    )

    # c and cxx: the compiler wrapper that links needs them
    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("fortran", type="build")

    # parton distributions through LHAGLUE (STRUCTFUNC with ILIB = 2)
    depends_on("lhapdf")

    # the ROOT tree format is loaded at run time
    depends_on("hepmc3 +rootio", when="+hepmc3")

    # Event output in HepMC3 format: https://github.com/spiesber/DJANGOH/pull/3
    patch(
        "https://github.com/eic/DJANGOH/compare/e356b847bcacf2f1596ac4ea42c677cef0614176...4a8831d3c6de8e506e364d2216862aed26fc6309.patch?full_index=1",
        sha256="eb32287f51681df2fca28438ce537edfa4f34209b6e182fa275fc31084883749",
        when="+hepmc3",
    )

    test_requires_compiler = True

    # fixed-form sources of Makefile-sample; cernlibs.f replaces CERNLIB
    sources = (
        "djangoh_l", "djangoh_u", "djangoh_p", "djangoh_t", "sophia-dj",
        "pythia-6.4.24-dj", "jetset7409", "cernlibs",
    )  # fmt: skip

    @property
    def main_source(self):
        """HERACLES and the main program: djangoh_h.f is version 4.6.20"""
        if self.spec.satisfies("@4.6.20"):
            return "djangoh_h.f"
        return f"djangoh_h-{self.version}.f"

    def install(self, spec, prefix):
        fc = Executable(self.compiler.fc)
        # -ffp-contract=off: JETSET 7.4 does not terminate with fused multiply-add (x86_64_v3)
        flags = ["-O2", "-g", "-fno-automatic", "-std=legacy", "-w", "-ffp-contract=off"]

        objects = []
        for source in [self.main_source] + [name + ".f" for name in self.sources]:
            obj = source[:-2] + ".o"
            fc("-c", *flags, "-o", obj, source)
            objects.append(obj)
        fc("-c", *flags, "-ffree-form", "-o", "gmc_random.o", "gmc_random.f")
        objects.append("gmc_random.o")
        libs = ["-L" + spec["lhapdf"].prefix.lib, "-lLHAPDF"]

        if spec.satisfies("+hepmc3"):
            cxx = Executable(self.compiler.cxx)
            hepmc3 = spec["hepmc3"].prefix
            cxx(
                "-c", "-O2", "-g", "-std=c++17", "-I" + hepmc3.include,
                "-o", "djangoh_hepmc3.o", "djangoh_hepmc3.cxx",
            )  # fmt: skip
            objects.append("djangoh_hepmc3.o")
            cxx_lib = "-lc++" if spec.satisfies("platform=darwin") else "-lstdc++"
            libs += ["-L" + hepmc3.lib, "-lHepMC3", cxx_lib]

        mkdirp(prefix.bin)
        fc("-o", join_path(prefix.bin, "djangoh"), *objects, *libs)

        # the sample steering card, and the grids of the polarised parton distributions,
        # which DJANGOH reads from polpdf-gridfiles/ in the working directory
        mkdirp(prefix.share.djangoh)
        install("testrun-sample.in", prefix.share.djangoh)
        which("tar", required=True)("-xzf", "polpdf-gridfiles.tgz", "-C", prefix.share.djangoh)
        for manual in find(".", "djangoh_m-*.pdf", recursive=False):
            install(manual, prefix.share.djangoh)

    def test_sample_card(self):
        """integrate the cross section of the sample steering card and generate events"""
        # the card of the installation with parton distributions that need no data files
        # (PYTHIA's CTEQ5L instead of an LHAPDF set), a short integration and 100 events
        short = {
            "OUTFILENAM": "test",
            "STRUCTFUNC": "0 1 7",
            "INT-OPT-NC": "1 5 5 5 5 0 0 0 0",
            "INT-POINTS": "5000",
            "START": "100",
        }
        with open(join_path(self.prefix.share.djangoh, "testrun-sample.in")) as f:
            card = f.read().splitlines()
        if self.spec.satisfies("+hepmc3"):
            # format 1: text, direction 0: incoming lepton along +z
            start = card.index("START")
            card[start:start] = ["HEPMC3", "1 0"]
        with open("test.in", "w") as f:
            keyword = ""
            for line in card:
                f.write(short.get(keyword, line) + "\n")
                keyword = line.strip()

        djangoh = which(self.prefix.bin.djangoh, required=True)
        out = djangoh(input="test.in", output=str, error=str, timeout=600)

        match = re.search(r"Cross-section from HERACLES = +(\S+) +nb", out)
        assert match, "no cross section in the output of DJANGOH"
        cross_section = float(match.group(1))
        assert math.isfinite(cross_section) and cross_section > 0, match.group(0)
        with open("test_out.dat", errors="replace") as f:
            assert "NUMBER OF EVENTS REQUESTED  NEVENT =         100" in f.read()

        if self.spec.satisfies("+hepmc3"):
            with open("test.hepmc3") as f:
                events = [line for line in f if line.startswith("E ")]
            assert events, "no events in the HepMC3 file"
