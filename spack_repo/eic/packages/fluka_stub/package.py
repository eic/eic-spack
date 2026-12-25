# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.makefile import MakefilePackage

from spack.package import *


class FlukaStub(MakefilePackage):
    """Stand-in for FLUKA, to build generators that call FLUKA where FLUKA
    cannot be installed or distributed: the layout of the common blocks and
    a libfluka.so with the entry points of 'fluka +shared', which stop with
    a message. A program that is linked to it runs with the libfluka.so of
    a FLUKA installation in its place, since the two have the same name,
    symbols and common blocks.

    The version is the version of FLUKA whose common blocks these are. A
    program must not be run with another version of FLUKA unless its
    common blocks are the same."""

    homepage = "https://github.com/eic/fluka-stub"
    url = "https://github.com/eic/fluka-stub/archive/refs/tags/4-5.2.tar.gz"
    git = "https://github.com/eic/fluka-stub.git"

    maintainers("wdconinc")

    tags = ["eic"]

    # the include files, derived from those of FLUKA, are not under it
    license("MIT", checked_by="wdconinc")

    version("4-5.2", sha256="9b02a1428e46fe091638a09555865a7983136da4d908c02b148b9e94e5914d62")

    requires("platform=linux", msg="FLUKA is distributed for x86_64 GNU/Linux")
    requires("target=x86_64:", msg="FLUKA is distributed for x86_64 GNU/Linux")
    # the runtime library of the FLUKA libraries
    requires("%fortran=gcc", msg="FLUKA is distributed for gfortran only")

    depends_on("fortran", type="build")
    depends_on("gmake", type="build")

    @property
    def libs(self):
        return find_libraries("libfluka", root=self.prefix.lib, shared=True)

    @property
    def install_targets(self):
        return ["install", f"PREFIX={self.prefix}"]
