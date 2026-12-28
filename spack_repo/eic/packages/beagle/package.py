# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import os

from spack_repo.builtin.build_systems.makefile import MakefilePackage
from spack_repo.eic.packages.fluka.package import Fluka

from spack.package import *


class Beagle(MakefilePackage):
    """BeAGLE, Benchmark eA Generator for LEptoproduction: a general purpose
    eA Monte Carlo generator, with DPMJET for the nucleus, Pythia 6 for the
    elementary interaction, PyQM for energy loss, and FLUKA for the
    evaporation and break-up of the nuclear remnant.

    FLUKA cannot be distributed (https://fluka.cern/download/licences): with
    fluka=mount, BeAGLE is built without it and runs with the FLUKA that the
    user has at /opt/software/externals/fluka, a bind mount in a container,
    or at $BEAGLE_FLUKA. That directory is a FLUKA installation with
    lib/libfluka.so, which 'beagle-link-fluka <directory>' makes from the
    libraries of FLUKA."""

    homepage = "https://eic.github.io/software/beagle.html"
    url = "https://github.com/eic/BeAGLE/archive/refs/tags/v1.03.02.tar.gz"
    git = "https://github.com/eic/BeAGLE.git"

    maintainers("wdconinc")

    tags = ["eic"]

    # no license upstream

    version("1.03.02", sha256="5d4a166543bbc7fc48f2c813e6e1b7f5a37465dd98259da62a73835a9465a815")

    variant(
        "fluka",
        default="mount",
        values=("mount", "spack"),
        multi=False,
        description="FLUKA to run with: an installation that is mounted at "
        "/opt/software/externals/fluka, or the fluka package",
    )

    # CERN FLUKA 4, 'make rapgap', and overridable settings in the Makefile
    patch(
        "https://github.com/eic/BeAGLE/pull/3.diff?full_index=1",
        sha256="1154f1ae1623d388e525157deac001a3603204b1d790f69df43892999067e4f9",
        when="@1.03.02",
    )

    # The libraries of RAPGAP 3.302 that upstream copies in by hand; this is
    # RAPGAP 3.310, with the same common blocks. Not the releases on
    # hepforge.org, which automated downloads do not get.
    resource(
        name="rapgap",
        url="https://gitlab.cern.ch/jung/rapgap/-/archive/3.310/rapgap-3.310.tar.gz",
        sha256="a9820348ba22323fb82d92d0cf5410134b867ba043b93d42af85a7cb7c77b8a8",
        placement="rapgap",
    )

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

    # mathlib, kernlib and packlib; without PDFLIB, whose PDFSET and STRUCTM
    # would be used instead of those of LHAPDF
    depends_on("nanocernlib")
    # STRUCTA and SETLHAPARM (EPS09) are not in LHAPDF 6
    depends_on("lhapdf5")

    # BeAGLE runs with the FLUKA version it is built for, and no other: see
    # fluka-stub. For another version than the latest, 'beagle ^fluka-stub@4-5.1'
    depends_on("fluka-stub@4-5.0:4-5.2", type="build", when="fluka=mount")
    depends_on("fluka@4-5.0:4-5.2 +shared", type=("build", "link", "run"), when="fluka=spack")

    #: With fluka=mount, libfluka.so is not in an RPATH: it is the one of
    #: the FLUKA that the user has, which bin/BeAGLE finds at runtime
    unresolved_libraries = ["libfluka.so"]

    #: where FLUKA is at runtime with fluka=mount
    fluka_mount = "/opt/software/externals/fluka"

    #: read from $BEAGLESYS
    data_files = ("dpmjet.dat", "fitpar.dat", "shadowmapAu.dat", "shadowmapCa.dat")

    @property
    def fluka_prefix(self):
        """the FLUKA to build with"""
        name = "fluka" if self.spec.satisfies("fluka=spack") else "fluka-stub"
        return self.spec[name].prefix

    @property
    def fluka_version(self):
        """the FLUKA version to run with"""
        name = "fluka" if self.spec.satisfies("fluka=spack") else "fluka-stub"
        return self.spec[name].version

    @property
    def fluka_runtime(self):
        """the FLUKA to run with"""
        if self.spec.satisfies("fluka=spack"):
            return str(self.spec["fluka"].prefix)
        return self.fluka_mount

    @property
    def build_targets(self):
        cernlib = find_libraries(
            ["libnanocernlib_mathlib", "libnanocernlib_packlib"],
            root=self.spec["nanocernlib"].prefix,
            shared=False,
            recursive=True,
        ) or find_libraries(
            ["libnanocernlib_mathlib", "libnanocernlib_packlib"],
            root=self.spec["nanocernlib"].prefix,
            shared=True,
            recursive=True,
        )
        # the static library: librapgap33.a has a weak copy of its PFTOPDG
        lhapdf = find_libraries(
            "libLHAPDF", root=self.spec["lhapdf5"].prefix, shared=False, recursive=True
        )
        lhapdf_flags = (
            f"{lhapdf.joined()} -lstdc++" if lhapdf else self.spec["lhapdf5"].libs.ld_flags
        )
        # With fluka=mount, fluka-stub is not there at runtime and there is
        # no RPATH for libfluka.so: bin/BeAGLE sets LD_LIBRARY_PATH
        fluka_flags = f"-L{self.fluka_prefix.lib} -lfluka"
        # -fPIC: the common blocks that FLUKA initializes are then read from
        # libfluka.so through the GOT, and not copied into the executable
        fflags = (
            "-c -g -O2 -m64 -fPIC -fno-inline -fno-automatic -fno-align-commons "
            "-std=legacy -fallow-argument-mismatch -w"
        )
        return [
            "all",
            f"FLUKA={self.fluka_prefix}",
            f"CXXFLAGS={fflags}",
            f"LIB1={cernlib.ld_flags} -ldl -lm",
            f"LIB2={fluka_flags}",
            f"LIB3={lhapdf_flags}",
        ]

    def build(self, spec, prefix):
        with working_dir(self.build_directory):
            make("rapgap", f"RAPGAPSRC={join_path(self.stage.source_path, 'rapgap')}")
            make(*self.build_targets)

    def install(self, spec, prefix):
        libexec = join_path(prefix.libexec, "beagle")
        share = join_path(prefix.share, "beagle")
        mkdirp(prefix.bin, libexec, share)
        install("BeAGLE", libexec)
        # $BEAGLESYS, without the nuclear.bin of FLUKA that is in the sources
        for data_file in self.data_files:
            install(data_file, share)
        install_tree(join_path("PyQM", "qweight"), join_path(share, "PyQM", "qweight"))
        install_tree("Examples", join_path(share, "Examples"))
        install("README.md", share)

        scripts = os.path.dirname(__file__)
        substitutions = {
            "@PREFIX@": str(prefix),
            "@FLUKA@": self.fluka_runtime,
            "@FLUKA_VERSION@": str(self.fluka_version),
            "@LHAPDF5@": str(spec["lhapdf5"].prefix),
            "@ENTRY_POINTS@": " ".join(Fluka.shared_entry_points),
        }
        for script in ("BeAGLE", "beagle-link-fluka"):
            destination = join_path(prefix.bin, script)
            install(join_path(scripts, f"{script}.sh"), destination)
            filter_file(
                "|".join(substitutions),
                lambda match: substitutions[match.group(0)],
                destination,
                backup=False,
            )
            set_executable(destination)

    def setup_run_environment(self, env):
        env.set("BEAGLESYS", join_path(self.prefix.share, "beagle"))
