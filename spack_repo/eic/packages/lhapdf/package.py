# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import os

from spack_repo.builtin.packages.lhapdf.package import Lhapdf as BuiltinLhapdf

from spack.package import *


class Lhapdf(BuiltinLhapdf):
    __doc__ = BuiltinLhapdf.__doc__

    # wrappers/python/build.py links the extension module explicitly against
    # libpython (sysconfig LDLIBRARY). extends("python") only adds a build/run
    # dependency, so the compiler wrapper adds no RPATH for python's lib dir and
    # the resolve_shared_libraries post-install hook fails with
    # "libpython3.X.so.1.0 => not found".
    #
    # Extension modules should not link libpython (PEP 513); drop it, as in
    # https://gitlab.com/hepcedar/lhapdf/-/merge_requests/129 (head 1494464a).
    patch("lhapdf-6.5.4-python-no-libpython.patch", when="@6.5.4:6.5.6 +python")
    # Older build.py versions also link libpython but the patch does not apply:
    # make python a link dependency there so libpython gets an RPATH.
    depends_on("python", type=("build", "link", "run"), when="@:6.5.3 +python")

    def patch(self):
        # tests/testunc.py imports the lhapdf python module, which is not
        # importable from the build tree before install (it is exercised by
        # test_python below instead); drop it from the build-time tests.
        filter_file(r"\s*\btestunc\.py\b", "", "tests/Makefile.am")

    def check(self):
        # TESTS_ENVIRONMENT downloads the PDF sets used by the tests into a
        # shared tests/SETS directory before *each* test; in parallel the
        # downloads race ("tar: ...: Cannot open: File exists") and tests abort
        # on partially extracted sets. Run the tests serially.
        # LHAPDF_DATA_PATH is set to tests/SETS only, and the install prefix
        # does not exist yet, so every test that loads data aborts with
        # "Couldn't find required lhapdf.conf system config file". Provide
        # lhapdf.conf and pdfsets.index (for testindex) there.
        with working_dir(self.build_directory):
            mkdirp(join_path("tests", "SETS"))
            for f in ("lhapdf.conf", "pdfsets.index"):
                copy(f, join_path("tests", "SETS", f))
            make("check", parallel=False)

    def installcheck(self):
        # Upstream installcheck-local runs `lhapdf install CT10nlo`, which writes
        # a PDF set into the install prefix (and fails: "PDF data file location
        # not known"). Instead run the same tests against the installed library,
        # using the installed lhapdf.conf and the sets downloaded by check.
        tests = join_path(self.build_directory, "tests")
        data_path = ":".join([self.prefix.share.LHAPDF, join_path(tests, "SETS")])
        with working_dir(tests):
            for name in ("testalphas", "testgrid", "testindex"):
                # tests/.libs/<name> is the real binary, with RPATH to prefix/lib;
                # tests/<name> is a libtool wrapper using the build-tree library
                exe = join_path(tests, ".libs", name)
                if not os.path.exists(exe):
                    exe = join_path(tests, name)
                Executable(exe)(extra_env={"LHAPDF_DATA_PATH": data_path})

    def test_lhapdf_config(self):
        """check that lhapdf-config reports the installed version"""
        lhapdf_config = which(self.prefix.bin.join("lhapdf-config"), required=True)
        out = lhapdf_config("--version", output=str.split, error=str.split)
        assert str(self.spec.version) in out

    def test_python(self):
        """import the installed python module and check its version"""
        if not self.spec.satisfies("+python"):
            raise SkipTest("Package must be built with +python")
        python = self.spec["python"].command
        out = python(
            "-c", "import lhapdf; print(lhapdf.version())", output=str.split, error=str.split
        )
        assert str(self.spec.version) in out
