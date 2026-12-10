# Copyright 2013-2024 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems import generic
from spack_repo.builtin.build_systems.cmake import CMakePackage
from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class OnlineDistribution(CMakePackage, Package):
    """EIC/ePIC online data distribution system including event libraries
    and performance monitoring tools."""

    homepage = "https://github.com/eic/online_distribution"
    url = "https://github.com/eic/online_distribution/archive/refs/tags/2026.11.14.tar.gz"
    git = "https://github.com/eic/online_distribution.git"

    maintainers("wdconinc", "mpurschke")

    tags = ["eic"]

    license("UNKNOWN", checked_by="wdconinc")

    version(
        "2026.12.01", sha256="b7809d8f0551210d37aad1109aea1e5b525e497f73b576637e33296c79cfe168"
    )
    version(
        "2026.11.20", sha256="623a49373db0d48d23e72cab060a7f61dc19fb438cb92ae472564adb93d0fef9"
    )
    version(
        "2026.11.18", sha256="51dc4de2c56ca0635e4d66f73fe9797a84727f89fc3a545075b0cbbf3551fb97"
    )
    version(
        "2026.11.14", sha256="225fa73d1a4f18b6efb15aa76e4df9b972d5a9727b841267d11a846898b4ba2f"
    )
    version(
        "ePIC",
        branch="ePIC",
        git="https://github.com/sPHENIX-Collaboration/online_distribution.git",
        deprecated=True,
    )

    build_system(
        conditional("generic", when="@ePIC"),
        conditional("cmake", when="@2026.11.14:"),
        default="cmake",
    )

    depends_on("cxx", type="build")
    with when("build_system=generic"):
        depends_on("autoconf", type="build")
        depends_on("automake", type="build")
        depends_on("gmake", type="build")
        depends_on("libtool", type="build")
        depends_on("m4", type="build")
    with when("build_system=cmake"):
        depends_on("cmake@3.14:", type="build")

    depends_on("root")
    depends_on("boost")
    depends_on("lzo")
    depends_on("zlib-api")
    depends_on("bzip2")

    @when("build_system=generic")
    def patch(self):
        # Remove hardcoded /opt/local paths from eventlibraries/Makefile.am
        filter_file(r" -L/opt/local/lib", "", "eventlibraries/Makefile.am")
        filter_file(r" -I/opt/local/include", "", "eventlibraries/Makefile.am")

    @when("build_system=cmake")
    def patch(self):
        # With `using namespace std`, libc++ resolves bind() to std::bind
        for f in ["eventServer.cc", "eventServer_classic.cc"]:
            filter_file(r"if \( bind\(", "if ( ::bind(", join_path("eventlibraries", f))
        if self.spec.satisfies("platform=darwin"):
            # Apple ld does not support GNU ld's --no-as-needed, and needs
            # dynamic_lookup for pinit() and process_event(), which the user's
            # analysis code provides at load time
            filter_file(
                r"-Wl,--no-as-needed", "-Wl,-undefined,dynamic_lookup", "pmonitor/CMakeLists.txt"
            )

    def cmake_args(self):
        args = []
        if self.spec.satisfies("platform=darwin"):
            # Upstream only adds -DLinux on Linux; without it, sources fall back
            # to IRIX-era code paths (<bstring.h>, sig_handler(...)) on macOS.
            # Linux large-file APIs and MSG_CONFIRM do not exist on macOS.
            flags = ["-DLinux", "-DO_LARGEFILE=0", "-Doff64_t=off_t", "-Dlseek64=lseek"]
            flags.append("-DMSG_CONFIRM=0")
            args.append(self.define("CMAKE_CXX_FLAGS", " ".join(flags)))
        return args

    def setup_run_environment(self, env):
        env.set("ONLINE_MAIN", self.prefix)
        env.prepend_path("ROOT_INCLUDE_PATH", self.prefix.include.Event)
        env.prepend_path("ROOT_INCLUDE_PATH", self.prefix.include.pmonitor)

    def test_dlist(self):
        """list the packets in one event from the built-in test stream"""
        dlist = which(join_path(self.prefix.bin, "dlist"), required=True)
        out = dlist("-T", "-i", "-n", "1", output=str, error=str)
        assert "Event" in out
        for packet in ["1001", "1002", "1003", "1008"]:
            assert f"Packet  {packet}" in out, f"packet {packet} missing in:\n{out}"


class GenericBuilder(generic.GenericBuilder):
    def install(self, pkg, spec, prefix):
        for subdir in ["eventlibraries", "pmonitor"]:
            with working_dir(subdir):
                autoreconf = Executable("autoreconf")
                autoreconf("-fvi")
                configure = Executable("./configure")
                configure(f"--prefix={prefix}")
                make("CPPFLAGS=-DLinux -DHAVE_GETOPT_H=1")
                make("install")
