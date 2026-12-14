# Copyright 2013-2022 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class Npsim(CMakePackage):
    """DD4hep-based simulation plugins, front-end, and related utilities."""

    homepage = "https://github.com/eic/npsim"
    url = "https://github.com/eic/npsim/archive/refs/tags/v1.0.0.zip"
    git = "https://github.com/eic/npsim.git"
    list_url = "https://github.com/eic/npsim/tags"

    tags = ["eic"]

    maintainers = ["wdconinc"]

    version("main", branch="main")
    version("1.10.0", sha256="9faf4b309553b2e44124801b2ecc811eb7b630bdb1f8e802e928828af7d3a294")
    version("1.9.0", sha256="985cc53a2d5b69a539ef3681d093017822cb4ff6632b44eba39dfdb9255d1424")
    version("1.8.0", sha256="85ad5733ceb109b03198c3b2fa5f0d9de74675540d22ec89f70886f366445b61")
    version("1.7.0", sha256="90055c2cc49ac044e29a61a18acc62893a86946b428807c63aa4de87ba4f9eac")
    version("1.6.1", sha256="3c9cfc259017d265fe41df518885da14699403641b15e440ca2893c56df9b292")
    version("1.6.0", sha256="d388f91fd1098657ac944821c03a306bb2bdc1dcbf289b485dcd544e0977c40d")
    version("1.5.2", sha256="7f21713e47e35631e0a859838236c8923f589b49f19530733bd06eb214358cc9")
    version("1.5.1", sha256="2eaafee95fc0fce0e4f8907eedbe3568829a07bfc716667d7355d905de31c4ce")
    version("1.5.0", sha256="9f9275da048a44ce1480ad63742bc67a8e2629f56bacf4ad993efdc5ab6d9fc6")
    version("1.4.7", sha256="6235742e7b27ed7b6f8ed4f8ff8b5e6ff779e06eed4951975c6557cf9207c62e")
    version("1.4.6", sha256="645d6b7791c9d478e081e9da04578e9233f784b692b01bda6ec349871788fb12")
    version("1.4.5", sha256="6d0276872a497cb17da42391e7ceb58f920ca50275a81a7e7216a9b00021b059")
    version("1.4.4", sha256="871677d2bcbedba06d844fd9ed8e4835c56d2b2ca1168e55f678ec50ee8daa61")
    version("1.4.3", sha256="4d636863d02d70897ddf036b4003e47f7e0c85125268f92f880c98e25bd38ce4")
    version("1.4.2", sha256="7cd83a6cceea42c9a74cbb10fbd069b658c1bb263fce507d42e62570f5c040cf")
    version("1.4.1", sha256="74d1c2c8fb8e8a05d9daaf228214f2054e3147f30ec13581e99f7549df8d4be3")
    version("1.4.0", sha256="77c40277c3439b191e5f7508263b4b0a73c05bda00c8c1408065a2e4479de688")
    version("1.3.0", sha256="6870ca80c6255d1a35b0d05c70e86c7f252e8401dfb53759cbec8a93c5d74794")
    version("1.2.0", sha256="2a7e039dfcf8ed4c8a22fc9cb00bf73859537b3ee83a5bb128cc1ef451763865")
    version("1.1.1", sha256="d1a34efd22832f0da863e5712d342153ca63520acccf9516b47ff3cb2ed4e935")
    version("1.1.0", sha256="0ca9a88560eae22ecce3ffee4cdb38ee21bea8fa7330fded8f896b93679bf5a3")
    version("1.0.0", sha256="eccfb93ad47a3788c0d03a522c640e4510b3a3cba2771e92b136a246b7211f50")

    variant("http", default=False, description="Build web display services")
    variant("geocad", default=False, description="Build the geocad interface")

    depends_on("cxx", type="build")

    depends_on("fmt +shared")
    depends_on("root")
    depends_on("py-pyyaml", type="build")
    depends_on("py-jinja2", type="build")
    depends_on("spdlog")
    depends_on("root +http", when="+http")
    depends_on("dd4hep +ddg4")
    depends_on("dd4hep@1.18:")
    depends_on("opencascade", when="+geocad")
    depends_on("py-six")

    def cmake_args(self):
        args = [self.define_from_variant("USE_GEOCAD", "geocad")]
        args.append("-DCMAKE_CXX_STANDARD=20")
        # Keep the install RPATH; dd4hep_set_compiler_flags() otherwise sets
        # CMAKE_SKIP_INSTALL_RPATH on Linux, https://github.com/eic/npsim/pull/95
        args.append(self.define("DD4HEP_SET_RPATH", True))
        return args

    def test_plugins(self):
        """check that the plugin library provides the npsim Geant4 actions"""
        libs = find_libraries("libNPDetPlugins", root=self.prefix, shared=True, recursive=True)
        assert libs, "libNPDetPlugins not found"
        listcomponents = which(
            "listcomponents_dd4hep", path=self.spec["dd4hep"].prefix.bin, required=True
        )
        out = listcomponents(libs[0], output=str, error=str)
        assert out.strip(), "no components declared in libNPDetPlugins"
        if self.spec.satisfies("@1.6:"):
            assert "Geant4TVEicParticleHandler" in out

    def test_help(self):
        """check that npsim parses its command line options"""
        # npsim.py is a python script; run it with the python dd4hep uses
        python = self.spec["python"].command
        out = python(join_path(self.prefix.bin, "npsim.py"), "--help", output=str, error=str)
        assert "--compactFile" in out
