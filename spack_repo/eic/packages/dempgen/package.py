# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import os
import re

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class Dempgen(CMakePackage):
    """DEMPgen is an event generator for Deep Exclusive Meson Production
    (pion, kaon and pi0 electroproduction), with modules for the EIC and
    for SoLID at Jefferson Lab."""

    homepage = "https://github.com/JeffersonLab/DEMPgen"
    url = "https://github.com/JeffersonLab/DEMPgen/archive/refs/tags/v1.2.5.tar.gz"
    list_url = "https://github.com/JeffersonLab/DEMPgen/tags"
    git = "https://github.com/JeffersonLab/DEMPgen.git"

    maintainers("sjdkay")

    tags = ["eic"]

    license("GPL-3.0-only")

    version("master", branch="master")
    version("1.2.5", sha256="cc18398fa4d06a25e8c28689e763c9f3610bddb863e1b265e5e9c1befbcf854d")
    version("1.2.4", sha256="7a7a5cce639e3dc2fb0424f602d2b8414751f88609a727511144cad43432799f")
    version("1.2.3", sha256="9f9f259c6329e9863e73a25ef4b8333e01d040fbf9f58324075151b92c6e1aae")
    # 1.2.2 and older read their input files relative to the working directory, not from $DEMPgen

    # CMake 4 does not configure projects that require CMake older than 3.5;
    # the project has no install rules: https://github.com/eic/DEMPgen/pull/3
    patch(
        "https://github.com/eic/DEMPgen/commit/539d4b4788cbbaec36a8d7a8ef6e28b2e19a68b9.patch?full_index=1",
        sha256="9e562e96b41a15050c9d87d5c0eb87f3a452db4e9c234fa7c5dd3ae3657adb25",
    )
    # ROOT 6.42 headers do not include <iostream> anymore: https://github.com/eic/DEMPgen/pull/4
    patch(
        "https://github.com/eic/DEMPgen/commit/5548a781319516b6f4acfdb401ca897977e6d321.patch?full_index=1",
        sha256="fbf47bd03be52cdb177146bce26cc29c832af2469e05522f8e9ea75dabc8a7f2",
    )
    # Output is written to $DEMPgen/data/output, that is into the installation prefix:
    # take the output directory from $DEMPGEN_OUTPUT_DIR if that is set:
    # https://github.com/eic/DEMPgen/pull/5
    patch(
        "https://github.com/eic/DEMPgen/commit/0c4863635592c98b6bfb7ffc07c710e150e2cb00.patch?full_index=1",
        sha256="e071da77e7764fde27a6e8812cbf1dc2ac8a63fdd594541cc839630403271c10",
    )

    # the project enables C as well
    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("cmake@3.10:", type="build")

    depends_on("root")

    # the configuration files, the input files that DEMPgen reads from $DEMPgen
    # (with the layout of the source tree), and the output of Test_EIC.json;
    # 1.2.5 does not have Test_EIC.json anymore
    data = (
        "Config_EIC.json",
        "Config_SoLID.json",
        "Test_EIC.json",
        "reference_output",
        join_path("data", "input"),
        join_path("src", "eic_evgen", "CrossSection_Params"),
    )

    @run_after("install")
    def install_data(self):
        share = self.prefix.share.dempgen
        for name in self.data:
            if not os.path.exists(name):
                continue
            if os.path.isdir(name):
                install_tree(name, join_path(share, name))
            else:
                mkdirp(os.path.dirname(join_path(share, name)))
                install(name, join_path(share, name))

    def setup_run_environment(self, env):
        # DEMPgen does not run without $DEMPgen; write to the working directory by default
        env.set("DEMPgen", self.prefix.share.dempgen)
        env.set("DEMPGEN_OUTPUT_DIR", ".")

    def test_eic(self):
        """generate the events of a short configuration in the working directory"""
        share = self.prefix.share.dempgen
        dempgen = which(self.prefix.bin.DEMPgen, required=True)
        dempgen.add_default_env("DEMPgen", share)
        dempgen.add_default_env("DEMPGEN_OUTPUT_DIR", ".")
        config = join_path(share, "Test_EIC.json")
        if not os.path.exists(config):
            # Config_EIC.json (file_name DEMPgen_EIC_test as well) with as many tries
            with open(join_path(share, "Config_EIC.json")) as f:
                text, count = re.subn(r'"n_events" *: *\d+', '"n_events" : 100000', f.read())
            assert count == 1, "no n_events in Config_EIC.json"
            config = "Test_EIC.json"
            with open(config, "w") as f:
                f.write(text)
        dempgen(config, output=str, error=str, timeout=600)

        # eic_<file_name of the configuration>: summary, events and tree
        with open("eic_DEMPgen_EIC_test.txt") as f:
            summary = f.read()
        tried = re.search(r"Total events tried +(\d+)", summary)
        recorded = re.search(r"Total events recorded +(\d+)", summary)
        assert tried and recorded, "no event counts in the summary of DEMPgen"
        assert int(tried.group(1)) == 100000, tried.group(0)
        assert int(recorded.group(1)) > 0, recorded.group(0)
        assert re.search(r"Total events cut \+ recorded = events tried\? +Yes", summary)

        # 1.2.3 names the event file eic_input_<file_name>.dat for every output type
        if self.spec.satisfies("@1.2.4:"):
            events_file = "eic_DEMPgen_EIC_test.hepmc3"
        else:
            events_file = "eic_input_DEMPgen_EIC_test.dat"
        with open(events_file) as f:
            events = [line for line in f if line.startswith("E ")]
        assert len(events) == int(recorded.group(1)), "events missing in the HepMC3 file"
        assert os.path.getsize("eic_DEMPgen_EIC_test.root") > 0, "no ROOT file"
