from spack_repo.builtin.packages.madgraph5amc.package import Madgraph5amc as BuiltinMadgraph5amc

from spack.package import *


class Madgraph5amc(BuiltinMadgraph5amc):
    __doc__ = BuiltinMadgraph5amc.__doc__

    # 2.9.20 cannot load any model with python 3.13; 3.8 supports it.
    version("3.8.1", sha256="281b9055af99f45217dc99378c520215f3129e65a9ab2fde6636e274aa6cd692")

    @when("@3.8:")
    def patch(self):
        # MadGraph links the static libLHAPDF.a into every process it builds.
        # LHAPDF 6.5.5 and later need an external yaml-cpp, which has to come
        # after libLHAPDF.a on the link line; lhapdf-config puts it before.
        if self.spec.satisfies("^lhapdf@6.5.5:"):
            yaml_cpp = self.spec["yaml-cpp"].libs
            rpaths = " ".join(f"-Wl,-rpath,{d}" for d in yaml_cpp.directories)
            filter_file(
                r"^(\s*llhapdf\s*\+?=.*\$\(lhapdf\).*--libs\).*)$",
                rf"\1 {yaml_cpp.ld_flags} {rpaths}",
                "Template/LO/Source/.make_opts",
                "Template/NLO/Source/make_opts.inc",
            )
        # The link step lists only the PDF sets in the LHAPDF prefix, so sets
        # found through LHAPDF_DATA_PATH are "not valid" when a run starts.
        filter_file(
            "self.lhapdf_pdfsets = self.get_lhapdf_pdfsets_list(pdfsetsdir)",
            "self.lhapdf_pdfsets = self.get_lhapdf_pdfsets_list(self.get_lhapdf_pdfsetsdir())",
            "madgraph/interface/common_run_interface.py",
            string=True,
        )

    @when("@3.8:")
    def edit(self, spec, prefix):
        super().edit(spec, prefix)
        # Since 3.x the setting is per python version; "lhapdf" is not in the file.
        filter_file(
            r"^#?\s*lhapdf_py3\s*=.*$",
            f"lhapdf_py3 = {spec['lhapdf'].prefix.bin.join('lhapdf-config')}",
            "input/.mg5_configuration_default.txt",
            "input/mg5_configuration.txt",
        )
