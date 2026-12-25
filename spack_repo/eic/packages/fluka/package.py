import os

from spack.package import *


class Fluka(Package):
    """FLUKA is a general purpose Monte Carlo code for the interaction
    and transport of hadrons, leptons, and photons from keV (with the
    exception of neutrons, tracked down to thermal energies) to cosmic
    ray energies in any material.

    Note: A manual download is required for FLUKA.
       Spack will search your current directory for the download file.
       Alternatively, add this file to a mirror so that Spack can find it.
       For instructions on how to set up a mirror, see
       https://spack.readthedocs.io/en/latest/mirrors.html"""

    homepage = "https://fluka.cern"
    list_url = "https://fluka.cern/download/latest-fluka-release"
    url = "https://flukafiles.web.cern.ch/flukafiles/fluka-4-2.3/fluka-4-2.3.x86-Linux-gfor9.tgz"

    maintainers = ["wdconinc"]

    tags = ["eic"]

    version("4-5.2", sha256="651324610be0c724a89f35efeacc91804d7a9b9064d61fe81c3f439677a773dc")
    version("4-5.1", sha256="99164feb89d43690533ca773c482d89571cbac99fcc34e6de790b379b88364ba")
    version("4-5.0", sha256="b4e2911be9e2ad2cbdc6a66caa3d43da5ed26201b414c7155f5f7680fc375685")
    version("4-4.1", sha256="3554ea259ac954f8fe6291fd23f8c64221afd8ac55763baca12dd5304ac3e040")
    version("4-4.0", sha256="787fac304974ac5381ab46fa870ddc82d58b5adbac3c5fbf3bc6d230f3aa29ad")
    version("4-3.4", sha256="be3197c8162b4e2727dcda88c1b35320b8b01152c3ca9e83c4567bfb8da2b02b")
    version("4-3.3", sha256="f22a6e81ac4e149baabac4cf5d5060bf2d5190774f1bd299b6891988fd1e93a1")
    version("4-3.2", sha256="9c196cb2dccc07fbe46e0e20e6355621069d3a5eb762927c4e58766d6bce51b7")
    version("4-3.1", sha256="e4174e3bcd8eb728cb581028a13e38168ed763bfb57dcf324559991daa906dc5")
    version("4-3.0", sha256="d9f7f4ec0764c35a24ed412e48d7017d03966a0e3a6515b0c171539c5cc995f7")
    version("4-2.2", sha256="15fe7ad9e45604e1e9f8c3a8c24db2c53181155712c07f7dee3242a890229997")
    version(
        "4-2.1",
        sha256="a78a8e9bdb75e4b7eda0c190dc7241b399d1abffcbc3fd6f42505b789f1cdb5f",
        url="file://{}/fluka-4-2.1.x86-Linux-gfor9.tgz".format(os.getcwd()),
    )
    version(
        "4-2.0",
        sha256="a3b3f9617079aa64d39632b32a01b65dc32375d01804bb80ae1d3e87de599393",
        url="file://{}/fluka-4-2.0.x86-Linux-gfor9.tgz".format(os.getcwd()),
    )

    variant(
        "shared",
        default=False,
        when="@4-5:",
        description="Build libfluka.so with the nuclear evaporation and break-up "
        "interface that DPMJET-based generators (BeAGLE) link to, so that those "
        "can be distributed without FLUKA",
    )

    # Only the precompiled libraries for x86_64 GNU/Linux are installed
    # conflicts, not requires("platform=linux"): the CI skips a package on a
    # platform that it conflicts with
    for platform in ("darwin", "windows", "freebsd"):
        conflicts(f"platform={platform}", msg="only the GNU/Linux libraries are packaged")
    requires("target=x86_64:", msg="FLUKA is distributed for x86_64 only on GNU/Linux")

    # the libraries are built with gfortran and need its runtime library,
    # and the tools are compiled with flags that only gcc has
    for language in ("c", "cxx", "fortran"):
        requires(f"%{language}=gcc", msg="FLUKA is distributed for the GNU compilers only")

    conflicts("%gcc@:7", when="@4.2.0")
    # the gfor9 libraries: gfortran 8 has libraries of its own
    conflicts("%gcc@:8", when="@4-5:")

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("fortran", type="build")
    depends_on("gmake", type="build")

    # fluka-config --lib: -lz
    depends_on("zlib-api", when="@4-5:")

    #: Entry points and common blocks of libfluka.so (+shared). The library is
    #: their link closure over the static libraries: all of libfluka.a cannot
    #: be linked, since it holds main programs and references to routines
    #: that are not distributed. Common blocks set by BLOCK DATA are listed
    #: so that their initialization is linked as well.
    shared_entry_points = (
        "amnama_",
        "evevap_",
        "exmsaz_",
        "explod_",
        "flmalc_",
        "flrndm_",
        "incini_",
        "ncdtrd_",
        "rninit_",
        "evaflg_",
        "fheavc_",
        "fheavy_",
        "frbkcm_",
        "genstk_",
        "nucdat_",
        "parevt_",
        "resnuc_",
    )

    manual_download = True

    @property
    def download_instr(self):
        v = self.spec.version
        file = self.file_for_version(v)
        url = f"https://flukafiles.web.cern.ch/flukafiles/fluka-{v}/{file}"
        return f"""Manual download is required for {self.spec.name}.
            Register as a FLUKA user at https://fluka.cern/download/registration,
            then authenticate and download {url} into the current directory."""

    def file_for_version(self, version):
        return f"fluka-{version}.x86-Linux-gfor9.tgz"

    def url_for_version(self, version):
        return f"file://{os.getcwd()}/{self.file_for_version(version)}"

    @property
    def libs(self):
        return find_libraries(
            "libfluka", root=self.prefix.lib, shared=self.spec.satisfies("+shared")
        )

    def build_shared(self):
        """link lib/libfluka.so from the static libraries"""
        library = join_path("lib", "libfluka.so")
        # the static libraries by path: -lfluka would find the output file
        libs = []
        for flag in Executable(join_path("bin", "fluka-config"))("--lib", output=str).split():
            archive = join_path("lib", f"lib{flag[2:]}.a")
            libs.append(archive if flag.startswith("-l") and os.path.exists(archive) else flag)
        fc = Executable(os.environ["FC"])
        fc(
            "-shared",
            "-o",
            library,
            "-Wl,-soname,libfluka.so",
            *[f"-Wl,-u,{symbol}" for symbol in self.shared_entry_points],
            "-Wl,--no-undefined",
            *libs,
        )
        # an entry point that is not in the libraries is not a link error
        defined = which("nm", required=True)("-D", "--defined-only", library, output=str)
        missing = [s for s in self.shared_entry_points if f" {s}\n" not in defined]
        if missing:
            raise InstallError(f"libfluka.so does not define: {', '.join(missing)}")

    def install(self, spec, prefix):
        with working_dir("src"):
            make()
        if spec.satisfies("+shared"):
            self.build_shared()
        install_tree("bin", prefix.bin)
        install_tree("lib", prefix.lib)
        install_tree("data", prefix.data)
        install_tree("include", prefix.include)
        install_tree("doc", join_path(prefix.share, "doc"))
        install_tree("examples", join_path(prefix.share, "examples"))
        for file in [
            "AUTHORS",
            "INSTALL",
            "LICENSE",
            "REFERENCES",
            "RELEASE-NOTES",
            "README.md",
            "Version.tag",
        ]:
            install(file, prefix.share)

    def setup_run_environment(self, env):
        env.set("FLUDIR", self.spec.prefix)
