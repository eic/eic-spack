from spack_repo.builtin.packages.py_uproot.package import PyUproot as BuiltinPyUproot

from spack.package import *


class PyUproot(BuiltinPyUproot):
    __doc__ = BuiltinPyUproot.__doc__

    # perf: list RNTuple sub-fields in O(N) instead of O(N^2)
    # https://github.com/scikit-hep/uproot/pull/1859
    patch(
        "https://github.com/scikit-hep/uproot5/commit/4f23baf875e292325aff824b4c7dad577f691e08.patch?full_index=1",
        sha256="330080c31e837b552dd25b526b3d9cfdcc49b59e81d708eb64b606330feff856",
        when="@5.7.8",
    )
    # Support RNTuple v1.0.1.0 format (attribute set record frame)
    patch(
        "https://github.com/scikit-hep/uproot5/commit/88e69d47caa8cdb1ab0f47ffa27b2a6d113896d9.patch?full_index=1",
        sha256="a5120c569b5402870851d38ad4a0ed357629519010f4e38e0770acdd6a7eeb8e",
        when="@5.5.2:5.7.1",
    )
    # Fix RNTuple _from_zigzag to apply bit shift on unsigned integers
    # https://github.com/scikit-hep/uproot5/pull/1593
    patch(
        "https://github.com/scikit-hep/uproot5/commit/ee1b1d550802ad9579a8c64d6a63903c7adbb06d.patch?full_index=1",
        sha256="094390ad52b3e28dc6c91a93b855b3ffe2e460adaf79f877b8389cfd28599aa0",
        when="@5.5.0:5.7.1",
    )

    # uproot 4 imports pkg_resources at runtime (uproot/extras.py), which was
    # removed from setuptools in 82.0.0
    depends_on("py-setuptools@:81", type=("build", "run"), when="@:4")

    def setup_build_environment(self, env):
        # python-venv adds the site-packages directory of a dependent to PYTHONPATH
        # only if it exists when the environment is set up, so it is missing while
        # the package itself is built and the install-time test_imports fails with
        # "No module named 'uproot'"
        venv = self.spec["python-venv"].package
        for directory in {venv.platlib, venv.purelib}:
            env.prepend_path("PYTHONPATH", join_path(self.prefix, directory))
