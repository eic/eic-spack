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
        "https://gitlab.com/eic/mceg/PYTHIA-RAD-CORR/-/archive/1.3.0/PYTHIA-RAD-CORR-1.3.0.tar.gz"
    )
    list_url = "https://gitlab.com/eic/mceg/PYTHIA-RAD-CORR/-/tags"
    git = "https://gitlab.com/eic/mceg/PYTHIA-RAD-CORR.git"

    maintainers("wdconinc")

    tags = ["eic"]

    version("1.3.0", sha256="ac08b2ef65e2c04939d810e172639af826bed7ebf08c23b97bc067d14a62e06a")

    variant(
        "tpythia6",
        default=False,
        description="Build libPythia6.so, which stands in for the library of the same "
        "name that ROOT's TPythia6 loads (and that pythia6 installs)",
    )

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("fortran", type="build")

    depends_on("nanocernlib")
    # LHAGLUE interface; the steering cards with Pythia's internal PDFs
    # (MSTP(52)=1, as in the early science cards) read no LHAPDF set
    depends_on("lhapdf")

    # ROOT only for the (not built) c++ wrappers, an error without nanocernlib,
    # LHAPDF link flags as an option, libPythia6.so as an option, and a
    # STRUCTA that stops for LHAPDF6, which has none (nuclear PDFs)
    patch("cmake.patch", when="@1.3.0")

    def cmake_args(self):
        lhapdf = find_libraries("libLHAPDF", self.spec["lhapdf"].prefix, recursive=True)
        return [
            self.define("BUILD_CPP", False),
            self.define_from_variant("BUILD_TPYTHIA6", "tpythia6"),
            self.define("STRUCTA_STUB", self.spec.satisfies("^lhapdf@6:")),
            self.define("LHAPDF_LIBRARIES", lhapdf.ld_flags),
            # cmake_minimum_required(VERSION 3.1) is refused by CMake 4
            self.define("CMAKE_POLICY_VERSION_MINIMUM", "3.5"),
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
