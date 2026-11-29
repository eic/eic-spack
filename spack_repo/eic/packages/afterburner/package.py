# Copyright 2013-2021 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)


import math

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class Afterburner(CMakePackage):
    """An EIC Monte Carlo Afterburner for beam effects."""

    homepage = "https://github.com/eic/afterburner"
    url = "https://github.com/eic/afterburner/archive/refs/tags/v0.1.2.tar.gz"
    list_url = "https://github.com/eic/afterburner/tags"
    git = "https://github.com/eic/afterburner"

    maintainers = ["wdconinc", "DraTeots"]

    tags = ["eic"]

    version("main", branch="main")
    version("0.2.1", sha256="dbdac15f808c5bc8df20909b1892071ee31a2720ef6c6d3969eaf20f635c6b2f")
    version("0.2.0", sha256="6d18d1f111426fd7b6710f7883ee2574e9c31d9c0e90c997695ae61660e9f7c2")
    version("0.1.3", sha256="765bbe5b9573967e1aeed276d45bd299f3cf52251b6ec9b42fff9e2229fee663")
    version("0.1.2", sha256="4de4d8ce9f76830a1e1a2b4b680a78baa5ed2f28f1aaac4c0e861c48bbff259e")
    version("0.1.1", sha256="a29f576e11debeaa2e1a1da87eb51bd58281f7fd547906159e41aefc4635f265")
    version("0.1.0", sha256="2a4c083323ba43944ac1b5cae66f5b45205042cff0adb80506feb2b95a075179")
    version("0.0.2", sha256="7e4f8e601bdca3691725b3cc22e72409eb85e8a48852bdeed944590864339cb5")
    version("0.0.1", sha256="53ac535cc1bfed3dd9d482d942622a472617d4d53771d5cbc9da4feac071b770")

    variant("root", default=False, description="Support reading ROOT files")
    variant("zlib", default=True, description="Support reading compressed files")

    # REQUIRED in abconv find_package ROOT
    requires("+root")

    depends_on("c", type="build", when="@:0.1.3")
    depends_on("cxx", type="build")

    depends_on("gsl")
    depends_on("hepmc3 +rootio")
    depends_on("clhep")
    depends_on("yaml-cpp")
    depends_on("root", when="+root")
    depends_on("zlib", when="+zlib")

    root_cmakelists_dir = "cpp"

    def patch(self):
        filter_file(r"add_subdirectory\(test\)", "#add_subdirectory(test)", "cpp/CMakeLists.txt")
        filter_file(r"enable_testing\(\)", "#enable_testing()", "cpp/CMakeLists.txt")

    def cmake_args(self):
        if "+root" in self.spec:
            cxxstd = self.spec["root"].variants["cxxstd"].value
        else:
            cxxstd = "11"
        args = [self.define("CMAKE_CXX_STANDARD", cxxstd)]
        return args

    def test_abconv(self):
        """run abconv on a small HepMC3 file and check the crossing angle"""
        if self.spec.satisfies("@:0.1.1"):
            raise SkipTest("beam configuration from the input file was introduced in 0.1.2")
        # two identical 18 GeV e- (along -z) on 275 GeV p (along +z) events, no crossing angle
        event = [
            "P 1 0 11 0.0 0.0 -18.0 18.0 0.000511 4",
            "P 2 0 2212 0.0 0.0 275.0 275.0016 0.938272 4",
            "V -1 0 [1,2]",
            "P 3 -1 11 1.0 0.0 -17.0 17.0294 0.000511 1",
            "P 4 -1 2212 -1.0 0.0 276.0 276.0034 0.938272 1",
        ]
        with open("input.hepmc", "w") as f:
            f.write("HepMC::Version 3.02.05\nHepMC::Asciiv3-START_EVENT_LISTING\n")
            for n in range(2):
                f.write(f"E {n} 1 4\nU GEV MM\n" + "\n".join(event) + "\n")
            f.write("HepMC::Asciiv3-END_EVENT_LISTING\n")

        abconv = which(self.prefix.bin.abconv, required=True)
        out = abconv("-f", "hepmc3", "--plot-off", "-o", "output", "input.hepmc", output=str)
        assert "Afterburner is ENABLED" in out

        events = 0
        beams = []
        with open("output.hepmc") as f:
            for line in f:
                fields = line.split()
                if fields and fields[0] == "E":
                    events += 1
                elif fields and fields[0] == "P" and fields[-1] == "4" and events == 1:
                    beams.append([float(x) for x in fields[4:7]])
        assert events == 2, f"expected 2 events in output, found {events}"
        assert len(beams) == 2, f"expected 2 beam particles in first event, found {len(beams)}"

        # the beams are no longer collinear: EIC crossing angle is 25 mrad
        dot = sum(a * b for a, b in zip(*beams))
        norm = (sum(a * a for a in beams[0]) * sum(b * b for b in beams[1])) ** 0.5
        crossing_angle = math.pi - math.acos(max(-1.0, min(1.0, dot / norm)))
        assert 0.010 < crossing_angle < 0.040, f"unexpected crossing angle {crossing_angle} rad"
