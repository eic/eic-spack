# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import os

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class Pythia6Eic(CMakePackage):
    """Pythia 6.428 as adapted for the EIC (PYTHIA-RAD-CORR, formerly
    pythiaeRHIC): the pythia6-eic steering card driver with the EIC tune,
    photoproduction to DIS in one sample, and radiative corrections
    with RADGEN."""

    homepage = "https://gitlab.com/eic/mceg/PYTHIA-RAD-CORR"
    url = (
        "https://gitlab.com/eic/mceg/PYTHIA-RAD-CORR/-/archive/1.3.1/PYTHIA-RAD-CORR-1.3.1.tar.gz"
    )
    list_url = "https://gitlab.com/eic/mceg/PYTHIA-RAD-CORR/-/tags"
    git = "https://gitlab.com/eic/mceg/PYTHIA-RAD-CORR.git"

    maintainers("wdconinc")

    tags = ["eic"]

    version("1.3.1", sha256="1c81bca69269f39e6dce444eb66334daab0cc94ed0a520e7972e4f9b5532d028")

    variant(
        "tpythia6",
        default=False,
        description="Build libPythia6.so, which stands in for the library of the same "
        "name that ROOT's TPythia6 loads (and that pythia6 installs)",
    )

    variant(
        "lhapdf",
        default="6",
        values=("5", "6"),
        multi=False,
        description="Major version of LHAPDF to link. The nuclear PDFs (EPS09) of the "
        "steering cards for nuclear beams, and their set numbers, are those of LHAPDF 5",
    )

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("fortran", type="build")

    depends_on("nanocernlib")
    # LHAGLUE interface; the steering cards with Pythia's internal PDFs
    # (MSTP(52)=1, as in the early science cards) read no LHAPDF set
    depends_on("lhapdf@6:", when="lhapdf=6")
    depends_on("lhapdf5", when="lhapdf=5")

    def patch(self):
        # PYPDFU calls STRUCTA for nuclear beams with nuclear PDFs (EPS09).
        # LHAPDF6 has none, and the one of nanocernlib (PDFLIB) would be
        # linked after a setup through LHAPDF: stop with a message instead.
        if self.spec.satisfies("lhapdf=6"):
            with open(join_path("src", "pythia", "structa_stub.f"), "w") as stub:
                stub.write(
                    "      SUBROUTINE STRUCTA(X,Q,A,UPV,DNV,USEA,DSEA,STR,CHM,BOT,TOP,GLU)\n"
                    "      IMPLICIT DOUBLE PRECISION (A-H,O-Z)\n"
                    "      WRITE(*,*) 'STRUCTA: nuclear PDFs need a build with LHAPDF5'\n"
                    "      STOP 1\n"
                    "      END\n"
                )

    def cmake_args(self):
        lhapdf_spec = self.spec["lhapdf5" if self.spec.satisfies("lhapdf=5") else "lhapdf"]
        lhapdf = find_libraries("libLHAPDF", lhapdf_spec.prefix, recursive=True)
        return [
            self.define("BUILD_CPP", False),
            self.define_from_variant("BUILD_TPYTHIA6", "tpythia6"),
            self.define("LHAPDF_LIBRARIES", lhapdf.ld_flags),
        ]

    @run_after("install")
    def install_steering_cards(self):
        for directory in sorted(find(self.stage.source_path, "STEER-FILES-*", recursive=False)):
            install_tree(
                directory, join_path(self.prefix.share, self.name, os.path.basename(directory))
            )

    def test_generate(self):
        """generate 100 events with an early science steering card"""
        card = join_path(
            self.prefix.share,
            self.name,
            "STEER-FILES-SIDIS-epESR",
            "input.9x130_q2_0to1_001.data_noradcor.eic",
        )
        with open(card) as original:
            lines = original.read().splitlines()
        # line 4: number of events, number of events to print
        lines[3] = "100,0"
        with open("card.eic", "w") as modified:
            modified.write("\n".join(lines) + "\n")
        pythia6_eic = which(self.prefix.bin.join("pythia6-eic"), required=True)
        with open("card.eic") as stdin:
            output = pythia6_eic(input=stdin, output=str.split, error=str.split)
        assert "Total Number of generated events" in output
        assert os.path.getsize(lines[0].strip().strip("'")) > 0
