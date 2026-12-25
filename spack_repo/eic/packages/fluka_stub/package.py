# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import os

from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class FlukaStub(Package):
    """Stand-in for FLUKA, to build generators that call FLUKA where FLUKA
    cannot be installed or distributed: the layout of the common blocks and
    a libfluka.so with the entry points of 'fluka +shared', which stop with
    a message. A program that is linked to it runs with the libfluka.so of
    a FLUKA installation in its place, since the two have the same name,
    symbols and common blocks.

    The version is the version of FLUKA whose common blocks these are. A
    program must not be run with another version of FLUKA unless its
    common blocks are the same."""

    homepage = "https://fluka.cern"

    maintainers("wdconinc")

    tags = ["eic"]

    has_code = False

    version("4-5.2")

    requires("platform=linux", msg="FLUKA is distributed for x86_64 GNU/Linux")
    requires("target=x86_64:", msg="FLUKA is distributed for x86_64 GNU/Linux")
    # the runtime library of the FLUKA libraries
    requires("%fortran=gcc", msg="FLUKA is distributed for gfortran only")

    depends_on("fortran", type="build")

    #: include files with the layout of the common blocks
    includes = (
        "dimpar.inc",
        "evaflg.inc",
        "fheavy.inc",
        "frbkcm.inc",
        "genstk.inc",
        "nucdat.inc",
        "parevt.inc",
        "part.inc",
        "resnuc.inc",
    )

    @property
    def libs(self):
        return find_libraries("libfluka", root=self.prefix.lib, shared=True)

    def install(self, spec, prefix):
        source = os.path.dirname(__file__)
        mkdirp(prefix.include, prefix.lib)
        for include in self.includes:
            install(join_path(source, "include", include), prefix.include)
        fc = Executable(os.environ["FC"])
        fc(
            "-shared",
            "-fPIC",
            "-std=legacy",
            # the layout of FLUKA, which is built with -falign-commons
            "-falign-commons",
            f"-I{prefix.include}",
            "-o",
            join_path(prefix.lib, "libfluka.so"),
            "-Wl,-soname,libfluka.so",
            join_path(source, "fluka_stub.f"),
        )
        # where FLUKA has its version, so that the two cannot be mistaken
        with open(join_path(prefix, "Version.tag"), "w") as tag:
            tag.write(f"Version: {spec.version} (stand-in without FLUKA)\n")
