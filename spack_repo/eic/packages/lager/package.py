# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import glob
import json
import math
import re

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class Lager(CMakePackage):
    """lAger is the Argonne generic l/A-event generator, a flexible MC generator
    system to simulate electro- and photo-production off nucleons and nuclei."""

    homepage = "https://eicweb.phy.anl.gov/monte_carlo/lager"
    url = "https://eicweb.phy.anl.gov/monte_carlo/lager/-/archive/3.7.0/lager-3.7.0.tar.gz"
    git = "https://eicweb.phy.anl.gov/monte_carlo/lager.git"

    tags = ["hep", "eic"]

    maintainers("wdconinc", "sly2j")

    license("GPL-3.0-or-later", checked_by="wdconinc")

    version("3.7.0", sha256="3ba025b744caae17e7109d8f8a19edd3e2ffdd79d07ff692373f15e92310f2f5")

    patch("fix-photospp-includes.patch", when="@3.7.0")
    # ROOT 6.38+ dereferences a null pointer in TDatabasePDG::AddParticle for a
    # stable particle with a negative PDG code that has no positive counterpart
    patch("root-6.38-unknown-particle.patch", when="@:3.7.0")
    # Link the libraries to all libraries they use (required on macOS)
    patch("link-libraries.patch", when="@:3.7.0")
    # Evaluate the jpacPhoto amplitudes only in the phase space for the pole mass
    # of the vector meson, for which they are defined
    patch("jpacphoto-pole-mass-phase-space.patch", when="@:3.7.0")

    depends_on("cxx", type="build")
    depends_on("fortran", type="build")
    depends_on("cmake@3.8:", type="build")

    depends_on("root +math")
    depends_on("boost +program_options +filesystem +system")
    depends_on("gsl")
    depends_on("hepmc")
    depends_on("hepmc3")
    depends_on("photos +hepmc +hepmc3")
    depends_on("jpacphoto")
    depends_on("fmt")

    conflicts("^boost@1.89:1.90", msg="Boost 1.89 and 1.90 do not ship a CMake config for system")

    def cmake_args(self):
        args = []
        # Add Find*.cmake modules to module path
        args.append(f"-DCMAKE_MODULE_PATH={self.package_dir}")
        # Set HepMC directory for FindHepMC.cmake
        args.append(f"-DHEPMC_DIR={self.spec['hepmc'].prefix}")
        # Set PHOTOS++ directory for Findphotospp.cmake
        args.append(f"-DPHOTOSPP_DIR={self.spec['photos'].prefix}")
        return args

    @run_after("install")
    def install_examples(self):
        # example configurations, where lAger's own installer puts them
        install_tree("examples", self.prefix.share.join("lager-examples"))

    def test_jpsi_electroproduction(self):
        """generate exclusive J/psi electroproduction events at the EIC to HepMC3"""
        events = 100
        example = join_path(
            self.prefix.share.join("lager-examples"),
            "eic",
            "25mrad",
            "jpsi-10on100.disp-jpsi-00-electron.json",
        )
        with open(example) as f:
            config = json.load(f)
        # a requested luminosity takes precedence over a number of events
        config["mc"].pop("lumi", None)
        config["mc"]["output_hepmc"] = "true"
        with open("jpsi.json", "w") as f:
            json.dump(config, f, indent=2)

        mkdirp("out")
        lager = which(self.prefix.bin.lager, required=True)
        out = lager(
            "-c", "jpsi.json", "-r", "1", "-e", str(events), "-o", "out", output=str, error=str
        )

        match = re.search(r"Total accepted cross section \[nb\]: +(\S+)", out)
        assert match, "lAger printed no total cross section"
        cross_section = float(match.group(1))
        assert math.isfinite(cross_section) and cross_section > 0, match.group(0)

        results = glob.glob(join_path("out", "*.hepmc"))
        assert results, "lAger wrote no HepMC3 file"
        generated, beams, final = 0, [], []
        with open(results[0]) as f:
            for line in f:
                fields = line.split()
                if not fields:
                    continue
                if fields[0] == "E":
                    if generated:
                        self._check_event(generated, beams, final)
                    generated += 1
                    beams, final = [], []
                elif fields[0] == "P":
                    # P <id> <vertex> <pdg> <px> <py> <pz> <e> <m> <status>
                    momentum = [float(x) for x in fields[4:8]]
                    if fields[9] == "4":
                        beams.append((int(fields[3]), momentum))
                    elif fields[9] == "1":
                        final.append((int(fields[3]), momentum))
        self._check_event(generated, beams, final)
        assert generated == events, f"{generated} events in {results[0]}, expected {events}"

    def test_jpacphoto_photoproduction(self):
        """generate J/psi photoproduction events at JLab with the jpacPhoto amplitudes"""
        events = 200
        lager = which(self.prefix.bin.lager, required=True)
        for name in ("bs-jpac_pomeron", "bs-jpac_pc4312", "bs-jpac_pc4440+4457"):
            with test_part(self, f"test_jpacphoto_photoproduction_{name}", purpose=name):
                example = join_path(
                    self.prefix.share.join("lager-examples"), "jlab", f"{name}.json"
                )
                with open(example) as f:
                    config = json.load(f)
                # a requested luminosity takes precedence over a number of events
                config["mc"].pop("lumi", None)
                with open(f"{name}.json", "w") as f:
                    json.dump(config, f, indent=2)

                mkdirp(name)
                out = lager(
                    "-c",
                    f"{name}.json",
                    "-r",
                    "1",
                    "-e",
                    str(events),
                    "-o",
                    name,
                    output=str,
                    error=str,
                    # without a finite maximum of the cross section lAger accepts no event
                    timeout=600,
                )

                match = re.search(r"Total number of generated events: +(\d+)", out)
                assert match, "lAger did not finish the generation"
                assert int(match.group(1)) == events, match.group(0)
                match = re.search(r"Total accepted cross section \[nb\]: +(\S+)", out)
                assert match, "lAger printed no total cross section"
                cross_section = float(match.group(1))
                assert math.isfinite(cross_section) and cross_section > 0, match.group(0)
                assert "Cross section maximum exceeded" not in out

    def _check_event(self, number, beams, final):
        """beams and final state of an event of e p -> e' p' J/psi(-> e+ e- (gamma))"""
        assert sorted(pdg for pdg, _ in beams) == [11, 2212], f"event {number}: beams {beams}"
        # PHOTOS adds radiative photons to the decay of the J/psi
        assert sorted(pdg for pdg, _ in final if pdg != 22) == [-11, 11, 11, 2212], (
            f"event {number}: final state {final}"
        )
        for i in range(4):
            before = sum(momentum[i] for _, momentum in beams)
            after = sum(momentum[i] for _, momentum in final)
            assert abs(before - after) < 1e-3, (
                f"event {number}: four-momentum component {i} is not conserved, "
                f"{before} GeV before and {after} GeV after"
            )
