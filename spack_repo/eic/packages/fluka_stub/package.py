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

    version("4-5.2", sha256="8e27acaf8235edecae5b811923a2593eb7ac344f62097477b3d03944906b1ad2")
    version("4-5.1", sha256="0903278f4488baf9de4a827e86357ecc363eb3718d18f863de000e95e7e1d76c")
    version("4-5.0", sha256="71702db245f976639e8bf18413dcf4abd32768ff40e45163b276234118446dd3")

    # conflicts, not requires("platform=linux"): the CI skips a package on a
    # platform that it conflicts with
    for platform in ("darwin", "windows", "freebsd"):
        conflicts(f"platform={platform}", msg="FLUKA is distributed for x86_64 GNU/Linux")
    requires("target=x86_64:", msg="FLUKA is distributed for x86_64 GNU/Linux")
    # the runtime library of the FLUKA libraries
    # conflicts, not requires("%fortran=gcc"): a requirement on the compiler
    # also holds for a reused spec, which has no build dependencies, and
    # an environment that includes the spack.lock of another does not
    # concretize ("cannot have a dependency on fortran")
    for compiler in (
        "acfl",
        "aocc",
        "atfl",
        "cce",
        "fj",
        "intel-oneapi-compilers",
        "intel-oneapi-compilers-classic",
        "llvm",
        "llvm-amdgpu",
        "nag",
        "nvhpc",
        "xl",
    ):
        conflicts(f"%fortran={compiler}", msg="FLUKA is distributed for gfortran only")

    depends_on("fortran", type="build")
    depends_on("gmake", type="build")

    @property
    def libs(self):
        return find_libraries("libfluka", root=self.prefix.lib, shared=True)

    @property
    def install_targets(self):
        return ["install", f"PREFIX={self.prefix}"]
