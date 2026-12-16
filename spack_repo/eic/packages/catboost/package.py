# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import os

from spack_repo.builtin.build_systems.cmake import CMakePackage, generator
from spack_repo.builtin.build_systems.cuda import CudaPackage
from spack_repo.builtin.build_systems.python import PythonExtension, PythonPipBuilder

from spack.package import *


class Catboost(CMakePackage, CudaPackage, PythonExtension):
    """CatBoost is a fast, scalable, high performance gradient boosting on
    decision trees library. Used for ranking, classification, regression and
    other machine learning tasks."""

    homepage = "https://catboost.ai"
    url = "https://github.com/catboost/catboost/archive/refs/tags/v1.2.10.tar.gz"
    git = "https://github.com/catboost/catboost.git"

    license("Apache-2.0")
    maintainers("wdconinc")

    version("1.2.10", sha256="ccbff5e411a2622c83dbb32281aefb9ac81ad88bdb12d1df83828c182f81af2a")

    variant(
        "libs",
        default=True,
        description="Build the C API libraries for model inference and training",
    )
    variant("python", default=True, description="Build the Python package")
    variant(
        "hnsw",
        default=False,
        when="+python",
        description="Build the catboost.hnsw module for approximate nearest neighbor search",
    )

    # Upstream drives its CMake build through conan (to fetch openssl, ragel,
    # swig, yasm) and a clang-only toolchain file. Here, all dependencies come
    # from Spack, and for the Python package pip only packages the prebuilt
    # extension.
    generator("ninja")

    depends_on("c", type="build")
    depends_on("cxx", type="build")

    # The CMake flags are clang-specific and the build links against the
    # vendored libc++; GCC is not supported upstream.
    for lang in ("c", "cxx"):
        requires(
            f"%{lang}=llvm@16:",
            f"%{lang}=apple-clang@15:",
            policy="one_of",
            msg="CatBoost can only be built with clang",
        )
        requires(f"%{lang}=llvm@18.1:", when=f"target=aarch64: %{lang}=llvm")

    with default_args(type="build"):
        # Upstream caps CMake below 4 because of conan-built dependencies
        # (https://github.com/catboost/catboost/issues/3031); conan is not used here.
        depends_on("cmake@3.24:")
        depends_on("ragel")
        depends_on("yasm", when="target=x86_64:")

    depends_on("openssl")

    with when("+cuda"):
        # https://github.com/catboost/catboost/issues/2755
        depends_on("cuda@11.4:12.2")
        # nvcc does not support clang 16+ as host compiler for these CUDA versions;
        # upstream passes --allow-unsupported-compiler as well
        requires("^cuda+allow-unsupported-compilers")
        conflicts("platform=darwin", msg="CUDA is only supported on Linux")

    with when("+python"):
        extends("python")

        with default_args(type="build"):
            depends_on("py-pip")
            depends_on("py-setuptools@70.1:82")
            depends_on("py-wheel")
            depends_on("py-cython@3.0.10:3.0")

        with default_args(type=("build", "run")):
            depends_on("py-numpy@1.16:2")

        with default_args(type="run"):
            depends_on("py-graphviz")
            depends_on("py-matplotlib")
            depends_on("py-pandas@0.24:3")
            depends_on("py-scipy")
            depends_on("py-plotly")
            depends_on("py-six")

    # For the compiled test of the C API
    test_requires_compiler = True

    @property
    def import_modules(self):
        # catboost.widget requires ipywidgets and the Jupyter widget, which is not built
        modules = ["catboost", "catboost.eval"]
        if self.spec.satisfies("+hnsw"):
            modules.append("catboost.hnsw")
        return modules

    @property
    def headers(self):
        headers = find_all_headers(self.prefix.include)
        # Both APIs are included without prefix, e.g. #include <c_api.h>
        headers.directories = [
            join_path(self.prefix.include, d) for d in ("catboost_model", "catboost_train")
        ]
        return headers

    @property
    def libs(self):
        return find_libraries(["libcatboostmodel", "libcatboost"], self.prefix.lib, shared=True)

    @property
    def build_targets(self):
        targets = ["catboost"]
        if self.spec.satisfies("+libs"):
            targets.extend(["catboostmodel", "catboost_train_interface"])
        if self.spec.satisfies("+python"):
            targets.append("_catboost")
        if self.spec.satisfies("+hnsw"):
            targets.append("_hnsw")
        return targets

    def patch(self):
        # setup_requires would try to fetch cmake, conan, cython and numpy
        # as Python distributions at build time; Spack provides them instead.
        filter_file(
            r"^\s*setup_requires=setup_requires,\s*$",
            "",
            join_path("catboost", "python-package", "setup.py"),
        )

    @run_before("cmake")
    def link_code_generators(self):
        # The CMake build expects code generators in <build>/bin, where the
        # conan recipe would otherwise copy them.
        bin_dir = join_path(self.build_directory, "bin")
        mkdirp(bin_dir)
        tools = ["ragel"]
        if self.spec.satisfies("target=x86_64:"):
            tools.append("yasm")
        for tool in tools:
            dst = join_path(bin_dir, tool)
            if not os.path.exists(dst):
                symlink(join_path(self.spec[tool].prefix.bin, tool), dst)

    def cmake_args(self):
        spec = self.spec
        components = ["app"]
        if spec.satisfies("+libs"):
            components.append("libs")
        if spec.satisfies("+python"):
            components.append("python-package")

        args = [
            self.define("CATBOOST_COMPONENTS", components),
            self.define("CMAKE_POSITION_INDEPENDENT_CODE", True),
            self.define("OPENSSL_ROOT_DIR", spec["openssl"].prefix),
            # openssl::openssl target and GNU ld link groups, see file
            self.define(
                "CMAKE_PROJECT_INCLUDE", join_path(self.package_dir, "spack_overrides.cmake")
            ),
            # Upstream links with -nodefaultlibs (see build/toolchains/clang.toolchain)
            self.define("CMAKE_C_STANDARD_LIBRARIES", "-lc -lm"),
            self.define("CMAKE_CXX_STANDARD_LIBRARIES", "-lc -lm"),
            self.define("HAVE_CUDA", "yes" if spec.satisfies("+cuda") else "no"),
        ]

        if spec.satisfies("+cuda"):
            args += [
                self.define("CUDAToolkit_ROOT", spec["cuda"].prefix),
                self.define("CMAKE_CUDA_RUNTIME_LIBRARY", "Static"),
                self.define("CMAKE_CUDA_FLAGS", "--allow-unsupported-compiler"),
            ]
            # Without cuda_arch, upstream builds for a list of architectures
            if not spec.satisfies("cuda_arch=none"):
                args.append(
                    self.define("CMAKE_CUDA_ARCHITECTURES", spec.variants["cuda_arch"].value)
                )

        return args

    def install(self, spec, prefix):
        # The generated CMake files have no install rules
        mkdirp(prefix.bin)
        install(join_path(self.build_directory, "catboost", "app", "catboost"), prefix.bin)

        if spec.satisfies("+libs"):
            # Same layout as upstream's catboost-model-lib Debian package
            libs_dir = join_path(self.build_directory, "catboost", "libs")
            src_dir = join_path(self.stage.source_path, "catboost", "libs")
            mkdirp(prefix.lib)
            for component, lib in (
                ("model_interface", "libcatboostmodel"),
                ("train_interface", "libcatboost"),
            ):
                install(join_path(libs_dir, component, f"{lib}.{dso_suffix}"), prefix.lib)
            for component, include_dir in (
                ("model_interface", "catboost_model"),
                ("train_interface", "catboost_train"),
            ):
                mkdirp(join_path(prefix.include, include_dir))
                for header in find(join_path(src_dir, component), "*.h", recursive=False):
                    install(header, join_path(prefix.include, include_dir))

        if spec.satisfies("+python"):
            build_options = [
                "--no-widget",
                f"--prebuilt-extensions-build-root-dir={self.build_directory}",
            ]
            if spec.satisfies("+hnsw"):
                build_options.append("--with-hnsw")
            try:
                pip_args = PythonPipBuilder.std_args()
            except TypeError:
                # spack-packages before spack/spack-packages#7482 take the package
                pip_args = PythonPipBuilder.std_args(self)
            with working_dir(join_path(self.stage.source_path, "catboost", "python-package")):
                python(
                    "-m",
                    "pip",
                    *pip_args,
                    f"--prefix={prefix}",
                    f"--config-settings=--build-option={' '.join(build_options)}",
                    ".",
                )

    def check(self):
        # Upstream's CMake registers its unit tests with CTest, but only the
        # targets in build_targets are built, so `ninja test` would fail on
        # missing executables. Instead, train a model with the built CLI.
        with working_dir(join_path(self.build_directory, "spack-check"), create=True):
            self._train_model(join_path(self.build_directory, "catboost", "app", "catboost"))

    def _train_model(self, catboost=None):
        """Train a small model with the command line tool, return the model path"""
        # Default input format: first column is the label, the others are features
        with open("train.tsv", "w", encoding="utf-8") as f:
            for i in range(100):
                x, y = (i * 7) % 10, (i * 3) % 10
                f.write(f"{int(x + y > 9)}\t{x}\t{y}\n")
        catboost = Executable(catboost or self.prefix.bin.catboost)
        catboost(
            "fit",
            "--learn-set",
            "train.tsv",
            "--loss-function",
            "Logloss",
            "--iterations",
            "10",
            "--model-file",
            "model.cbm",
            "--train-dir",
            "catboost_info",
        )
        # A relative model file is written to the train directory
        return join_path("catboost_info", "model.cbm")

    def test_cli(self):
        """Train a model with the catboost command line tool"""
        assert os.path.isfile(self._train_model())

    def test_imports(self):
        """Attempts to import modules of the installed Python package."""
        if self.spec.satisfies("~python"):
            raise SkipTest("Package must be installed with +python")
        super().test_imports()

    def test_model_api(self):
        """Load a trained model with the C model API"""
        if self.spec.satisfies("~libs"):
            raise SkipTest("Package must be installed with +libs")
        model = self._train_model()
        source = join_path(self.test_suite.current_test_data_dir, "model_api.c")
        libs = self.libs
        compiler = self["c"]
        cc = which(compiler.cc, required=True)
        cc(
            *self.headers.cpp_flags.split(),
            source,
            *libs.ld_flags.split(),
            *(f"{compiler.rpath_arg}{d}" for d in libs.directories),
            "-o",
            "model_api",
        )
        out = Executable("./model_api")(model, output=str, error=str)
        assert "float features: 2" in out
