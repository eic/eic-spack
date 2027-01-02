from spack_repo.builtin.packages.libuv.package import AutotoolsBuilder as BuiltinAutotoolsBuilder
from spack_repo.builtin.packages.libuv.package import Libuv as BuiltinLibuv

from spack.package import *


class Libuv(BuiltinLibuv):
    __doc__ = BuiltinLibuv.__doc__

    # lean4@4.37: needs UV_ENOEXEC of libuv 1.50. This is the archive of the tag,
    # without the configure script of libuv-v1.52.1-dist.tar.gz on dist.libuv.org.
    version(
        "1.52.1",
        sha256="478baf2599bfbc882c355288c9cb6f92e0e7dda435fa04031fa5b607cf3f414c",
        url="https://github.com/libuv/libuv/archive/refs/tags/v1.52.1.tar.gz",
    )

    with when("build_system=autotools"):
        depends_on("automake", type="build", when="@1.52.1")
        depends_on("autoconf", type="build", when="@1.52.1")
        depends_on("libtool", type="build", when="@1.52.1")
        depends_on("m4", type="build", when="@1.52.1")


class AutotoolsBuilder(BuiltinAutotoolsBuilder):
    def autoreconf(self, pkg, spec, prefix):
        if spec.satisfies("@1.52.1"):
            # autogen.sh generates an m4 macro that configure.ac needs
            Executable("./autogen.sh")()
        else:
            super().autoreconf(pkg, spec, prefix)
