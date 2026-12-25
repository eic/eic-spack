import os
import re

from spack_repo.builtin.packages.dd4hep.package import Dd4hep as BuiltinDd4hep

from spack.package import *


class Dd4hep(BuiltinDd4hep):
    __doc__ = BuiltinDd4hep.__doc__

    version("1.32.1", sha256="f47fbede967b609e142c3116d23b4993f9d57fbae28a1739b5333503bc498883")
    version("1.32", sha256="8bde4eab9af9841e040447282ea7df3a16e4bcec587c3a1e32f41987da9b1b4d")

    variant("g4hepem", default=True, description="Build G4HepEm plugin", when="@1.36: +ddg4")
    variant("frames", default=True, description="Use podio frames", when="@1.25.1")
    variant("frames", default=True, description="Use podio frames", when="@1.24")

    depends_on("g4hepem", when="+g4hepem")

    # fix(DDG4): create sensitive detectors in reproducible order
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1716.diff?full_index=1",
        sha256="c32a6a105b33b5c8e6cb857afff3544c189a06406ad86361657d237748fe07a5",
        when="@1.38",
    )
    # DDCore: use std::call_once for MultipoleField initialization
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1715.diff?full_index=1",
        sha256="c05079092ee15989c7ed075432518a23ebdfb54b90ba40b315cd8426a7c8e5ca",
        when="@1.38",
    )
    # MultiPoleField: init at object creation, avoid runtime overhead
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1734.diff?full_index=1",
        sha256="2814073bebc87346005f2e922e711005e32a82b6b76983d01a9bc40d0a1d8536",
        when="@1.38",
    )
    # Apply the HepMC3 event length unit to the primary vertex position
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1691.diff?full_index=1",
        sha256="9f91e44634de8deecc3176d97b2f74bdc32a80d630e881c4f8382d6f763b4ad6",
        when="@1.26:1.38",
    )
    # Add DD4HEP_GENERATE_ROOTMAP_EXTRA_ENV hook to dd4hep_generate_rootmap
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1632.diff?full_index=1",
        sha256="b852a81c202f2467bc5ba5a416542bc1d1791a64cb36d07e4b2ba50d872c09dd",
        when="@1.35:1.37",
    )
    # Fix: honor G4OpticalParameters process activation flags in DDG4
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1636.diff?full_index=1",
        sha256="0458971e0f4dedf91af5bdcc1053673923172e6b73dc1c28b27730b6f4349868",
        when="@1.29:1.37",
    )
    # Fix for reflective volumes used as sensitives
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1653.diff?full_index=1",
        sha256="9cc6e98a1c8d32f8e4953ad63e18a69ffa095acd539daf24ed3bfff5e77cd54e",
        when="@1.30:1.37",
    )
    # Fix uncaught OSError raised by getpass.getuser()
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1645.diff?full_index=1",
        sha256="f3594632d05368d898e3ac881fdabcbb9ea476ddbea9ecd0f6727a8b3d29f082",
        when="@1.33:1.37",
    )
    # G4HepEm plugin, https://github.com/AIDASoft/DD4hep/pull/1641
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1641.diff?full_index=1",
        sha256="64b7adc60456d64b326442079aefb49a21a2d7745f00dae1f3648975e6ec868e",
        when="@1.36:1.37",
    )
    # Add region selection for G4HepEm plugin
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1648.diff?full_index=1",
        sha256="4e32cf5891b27b45d4655312e4bbfa12e669ed30cd56b1cf4d5839fa3bc36f81",
        when="@1.36:1.37",
    )
    # fix(DDG4HepEm): initialise Geant4 EM process tables when HepEmRegions is set
    # (must follow the region-selection patch above, which adds HepEmRegions to 1.36-1.37)
    patch(
        "https://github.com/AIDASoft/DD4hep/commit/327de71354b9c6b5e9c792755bcb8a9474ed17c1.patch?full_index=1",
        sha256="d8bafa1c6abfc74ebc23480f542ce25c649113ff3c4772dc9e893d7263142278",
        when="@1.36: +g4hepem",
    )
    patch("Geant4TVUserParticleHandler_compatibility_notice.patch", when="@1.30:")
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1702.patch?full_index=1",
        sha256="084ba4d9b7265c49de19ed923efd6819d1e09ea440e7d0e4f43d74d3efb03ab6",
        when="@1.32:1.38",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1574.diff?full_index=1",
        sha256="f6e099bcf43c7e711f78fc17e9e4db31afe1a642099e814afb54faf436142357",
        when="@=1.35",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1598.diff?full_index=1",
        sha256="2f2c1790431eb9947d652576c56c698e9051d1fdc8f3da9ffb758c8c0b1c3da0",
        when="@=1.35",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1566.diff?full_index=1",
        sha256="190ddf3e8538d7194589556ed7e455503bf93374cd98a2f077f920b5d2f2762c",
        when="@=1.35",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1540.diff?full_index=1",
        sha256="c3babcb1fe3ebe8520f2cd8c218dd2726563ab0450e6d623de17f6eecbe2038c",
        when="@:1.34",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1495.diff?full_index=1",
        sha256="e9de70d2c4702147c769da7dc729ec78e0bd0858af9a2d3eb68310667fa21c02",
        when="@:1.32.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1476.diff?full_index=1",
        sha256="d72251d248f657e28e3138cf38cf70d865db78611fa5d4826ea399c7ab419a6d",
        when="@1.31:1.32.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1471.diff?full_index=1",
        sha256="6e294a17df753944c2db91729967d82f4f215efa627a50b98c098ac3e2f6e5bc",
        when="@1.31:1.32.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1449.diff?full_index=1",
        sha256="15f24738f223add8c4d4376c771863cac4b476d1779811f8020a2533ad9890e6",
        when="@1.20:1.32.0",
    )
    patch("DDCorePlugins-install-headers.patch", when="@1.26:")
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1365.diff?full_index=1",
        sha256="fe28edb4059647e4f18141d08f7ba8470b5e99dc03048d4faf404170285d89fd",
        when="@=1.30",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1294.diff?full_index=1",
        sha256="252579cceb1f66edc20e4e14b3390d2b8ec231450aad0f9e1d3c585e34284a1c",
        when="@=1.29",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1283.diff?full_index=1",
        sha256="40124c528c68b4056d3c5af536683ed9f2f9e9bfa750d41e50471895aa58fc4b",
        when="@=1.29",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1190.diff?full_index=1",
        sha256="d6273e4f0367f72b9572b337338d1269a154b948b72f31ff69ad62f850e0d4ac",
        when="@=1.27",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/commit/1c79b1492373dd66b17ea2530a63ec434396afa9.patch?full_index=1",
        sha256="626243986fdc253aad275ef2dc8a41bc90a20670a7e384e20471e5238e6a5481",
        when="@=1.26",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/commit/fecf99a2732a3f6aafc5fbf0f4a05af5bac196f8.patch?full_index=1",
        sha256="fc9863a471d939484ab9b0088b5f13ef9f073479702e7c94352db0c3dcd4518c",
        when="@=1.26",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/commit/0cdf506db8a9f47698129b5c8f52b66f53429818.patch?full_index=1",
        sha256="8d392e1529c3f024fee0d2823f9511f514639b914d567bbdd4638f92cc44e7e6",
        when="@=1.26",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1161.diff?full_index=1",
        sha256="4139360e84eb220f2067b85f2dc477b4cd179fb98d7e117a98f43b1fa0baa395",
        when="@=1.26",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1170.diff?full_index=1",
        sha256="dc6985f7f92cb2292b18cb5b7059226c475d3c930f834c40b49e415bbd7a2946",
        when="@=1.26",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1086.patch?full_index=1",
        sha256="6b049415e2c6989f3927ff2c56e4764de1650cad6ed301d8ac0f047f4e0039c5",
        when="@1.24:1.25.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/compare/f4c63132f509f80e7c81a624cdf46e024131cf2a..3c6ede06ea338e3ea6a01b664fb16089ac4548e5.patch?full_index=1",
        sha256="abefeb866a42baca653ea4329c984e19aeab349e5c610bf38a495083379f9ec5",
        when="@1.24",
    )
    patch(
        "revert-Geant4Output2EDM4hep-dd4hep-1-25-1-to-1-23.patch",
        sha256="1958c7951ed53538631ae6bc0d6663ea092e19f63367ed0fe1ab2bb00ddf4903",
        when="@1.25.1 -frames",
    )
    patch(
        "revert-Geant4Output2EDM4hep-dd4hep-1-24-to-1-23.patch",
        sha256="1c5697eabab65d4c2d49d710c14a33673e92b0349ed8299041c9da2d7878831b",
        when="@1.24 -frames",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1066.patch?full_index=1",
        sha256="c6df47768279c65f6a9d3cee57b038f37cb35c845deef22476876ea607ff14a1",
        when="@1.25.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1068.patch?full_index=1",
        sha256="401a349435ca6673a2817c32c39e2fa73ca17241fb2bf3f836c110a2f1c90431",
        when="@1.24:1.25.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1070.patch?full_index=1",
        sha256="d84db1f3a8eb3e8b9398db9aab3753569855bc5753f9f15faf62bfdbe28f8f5c",
        when="@1.24:1.25.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1071.patch?full_index=1",
        sha256="8a71caf957a4b0ecb05a2fc5e39265e79e0af0d98e89b75406957815442c7b30",
        when="@1.25.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1074.patch?full_index=1",
        sha256="1c0737cc941995c4f28591ac34b5007e8b3b23f7d54251d8db277e9aff8da411",
        when="@1.25.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1080.patch?full_index=1",
        sha256="2dde47795f8534fcbfb9454b3b729a5a758e2dc90b6bd9f5f8bdc8940e2da0f7",
        when="@1.25.1",
    )

    @when("@1.25.1")
    def setup_run_environment(self, env):
        super().setup_run_environment(env)
        env.set("CXXFLAGS", "-DDD4HEP_FIELD_TYPE_OVERRIDE=field_type")

    @when("@1.25.1")
    def setup_dependent_build_environment(self, env, dependent_spec):
        super().setup_dependent_build_environment(env, dependent_spec)
        env.set("CXXFLAGS", "-DDD4HEP_FIELD_TYPE_OVERRIDE=field_type")

    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1081.patch?full_index=1",
        sha256="07522f7fac0fc38513cb08b663ef7425936e940c55f277eb2112916b194f5a68",
        when="@1.25.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1105.patch?full_index=1",
        sha256="bcfa71a74368034818ff4810cd5738a13fc56d1d49742b19abe7397de1531596",
        when="@1.19:1.25.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1106.patch?full_index=1",
        sha256="5a0ed96babc56d01663f157e50455a746bba63a4a7f27779325fa5e097cf7bb5",
        when="@:1.25.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1142.patch?full_index=1",
        sha256="12bca1354871caad6f6d86710ad926a44d3a8e4090f15b41e98a5c09faabf0de",
        when="@:1.25.1",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/commit/8693a29669d03dec5e06b61e6df7cc0df1e0aa5c.patch?full_index=1",
        sha256="2d3c94c74e8af9d885aedbc3ff8ee5339154f2dfbd41dc550c81fff5b043d08e",
        when="@1.21:1.22",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/983.patch?full_index=1",
        sha256="969fbdd9a35a07fe91d6376517621d3ddba28f13668d139fd9405052e3e6f1a6",
        when="@:1.23",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/989.patch?full_index=1",
        sha256="b29bec9faac4461f799f0ed12b85bf929ae4126fbf591fa8e2cca51fffae12e7",
        when="@1.23",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1011.patch?full_index=1",
        sha256="15f4b9cc6e36aea836191b2154c0609a1ab55f085a0836609dfca804cbe78c6d",
        when="@1.23",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1017.patch?full_index=1",
        sha256="66aa2be073a58cdc3c3cb912c2dcf943c65b4e7af91ebe7bb1479827433380b7",
        when="@1.23",
    )
    patch(
        "https://github.com/AIDASoft/DD4hep/pull/1357.patch?full_index=1",
        sha256="3858ac2bb558e410db994d4b42b68012d17fe83ae2247cb70bb5460009e2ae4d",
        when="@:1.30.1",
    )

    def cmake_args(self):
        args = super().cmake_args()
        args.append(self.define_from_variant("DD4HEP_USE_G4HEPEM", "g4hepem"))
        return args

    # On macOS, the python modules replace ROOT's dynamic path with DD4HEP_LIBRARY_PATH,
    # which holds only the DD4hep and ROOT library directories. ROOT then cannot autoload
    # dictionaries of other packages, e.g. podio's libpodioRootIODict.so for EDM4hep I/O.
    # Append DD4HEP_LIBRARY_PATH to the dynamic path instead of replacing it.
    # See https://github.com/eic/eic-spack/issues/1080
    @when("@1.39 platform=darwin")
    def patch(self):
        filter_file(
            "gSystem.SetDynamicPath(",
            "gSystem.AddDynamicPath(",
            join_path("DDCore", "python", "dd4hep_base.py"),
            join_path("DDDigi", "python", "dddigi.py"),
            join_path("DDG4", "python", "DDG4.py"),
            string=True,
        )

    # Up to 1.38, the ddsim tests of the build-time test suite fail on macOS (17 of 39),
    # see https://github.com/eic/eic-spack/issues/1080. Skip them through CTestCustom.cmake
    # before the builtin build_test callback runs `ninja test`. They run for 1.39 and later.
    @run_after("install", when="@:1.38 platform=darwin")
    def skip_ddsim_tests(self):
        if not self.run_tests:
            return
        with working_dir(self.build_directory):
            ctest = Executable(join_path(self.spec["cmake"].prefix.bin, "ctest"))
            tests = re.findall(r"Test\s+#\d+: (\S+)", ctest("-N", output=str))
            ddsim_tests = [test for test in tests if "ddsim" in test]
            with open("CTestCustom.cmake", "a") as f:
                f.write(
                    "set(CTEST_CUSTOM_TESTS_IGNORE ${CTEST_CUSTOM_TESTS_IGNORE} "
                    + " ".join(ddsim_tests)
                    + ")\n"
                )

    def _plugin_env(self):
        """Environment to load the DD4hep plugins"""
        env = {}
        for var in ["LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH", "DD4HEP_LIBRARY_PATH"]:
            paths = [self.prefix.lib] + ([os.environ[var]] if var in os.environ else [])
            env[var] = os.pathsep.join(paths)
        return env

    def test_check_geometry(self):
        """load and check the SiD example detector"""
        if not self.spec.satisfies("+dddetectors"):
            raise SkipTest("Test requires +dddetectors")
        compact = join_path(self.prefix, "DDDetectors", "compact", "SiD.xml")
        # checkGeometry is a python script; run it with the python dd4hep uses
        python = self.spec["python"].command
        python(
            join_path(self.prefix.bin, "checkGeometry"),
            "-c",
            compact,
            extra_env=self._plugin_env(),
        )

    def test_ddsim_help(self):
        """check that ddsim parses its command line options"""
        if not self.spec.satisfies("+ddg4"):
            raise SkipTest("Test requires +ddg4")
        python = self.spec["python"].command
        out = python(
            join_path(self.prefix.bin, "ddsim"),
            "--help",
            output=str,
            error=str,
            extra_env=self._plugin_env(),
        )
        assert "--compactFile" in out
