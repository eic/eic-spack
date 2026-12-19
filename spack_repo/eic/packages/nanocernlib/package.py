# Copyright 2013-2020 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class Nanocernlib(CMakePackage):
    """nanocernlib is a collection of commonly used cernlib routines
    packaged with cmake to easily build on modern systems."""

    homepage = "https://github.com/sly2j/nanocernlib"
    url = "https://github.com/sly2j/nanocernlib/archive/v1.0.0.tar.gz"
    list_url = "https://github.com/sly2j/nanocernlib/releases"
    git = "https://github.com/sly2j/nanocernlib.git"

    tags = ["eic"]

    version("master", branch="master")
    version("1.1.0", sha256="ae75467f3c32173d2811770a500f366aa608271ef4439b08d6608bcab4a96d33")
    version("1.0.3", sha256="dfb5df26de4687a85a53a223014688a4af34eae391c310fd4b165e18c83a1674")
    version("1.0.2", sha256="d0d82d34ec382a508eed6abdf17debb21d07c0df740334496b1fe8c568e866aa")
    version("1.0.0", sha256="00b23d2613272951c1771d917ec0a7c30920e9d114caf1b421c44a806a06356a")

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("fortran", type="build")
    depends_on("cmake", type="build")

    def setup_build_environment(self, env):
        env.append_flags("CFLAGS", "-Wno-implicit-function-declaration")
        # K&R C: type mismatches are errors from GCC 14, and declarations
        # without prototype take no arguments from C23 (GCC 15)
        env.append_flags("CFLAGS", "-Wno-incompatible-pointer-types")
        env.append_flags("CFLAGS", "-Wno-int-conversion")
        env.append_flags("CFLAGS", "-std=gnu17")

    def cmake_args(self):
        # cmake_minimum_required(VERSION 3.0) is refused by CMake 4
        return [self.define("CMAKE_POLICY_VERSION_MINIMUM", "3.5")]
