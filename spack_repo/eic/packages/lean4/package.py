from spack_repo.builtin.packages.lean4.package import Lean4 as BuiltinLean4

from spack.package import *


class Lean4(BuiltinLean4):
    __doc__ = BuiltinLean4.__doc__

    version("4.37.1", sha256="5f5bfdb0155cd36348c7f109ddd8a8600f585de61a1843c1032dcecfbeaeefed")

    # src/runtime/uv/process.cpp uses UV_ENOEXEC
    depends_on("libuv@1.50:", when="@4.37:")
    # find_package(OpenSSL 3 REQUIRED COMPONENTS Crypto SSL)
    depends_on("openssl@3:", when="@4.32:")

    def cmake_args(self):
        args = super().cmake_args()
        if self.spec.satisfies("@4.33:"):
            # The builds of the stages get the options without a type only, not
            # -DCMAKE_INSTALL_PREFIX:STRING and -DUSE_GMP:BOOL as Spack writes them:
            # stage1 installs in /usr/local, and builds with GMP for ~gmp
            args.append(f"-DSTAGE1_CMAKE_INSTALL_PREFIX={self.prefix}")
            for stage in (0, 1):
                args.append(
                    f"-DSTAGE{stage}_USE_GMP={'ON' if self.spec.satisfies('+gmp') else 'OFF'}"
                )
            # leanc runs the compiler of the build otherwise: the wrapper of Spack,
            # that fails outside of a build
            args.append(f"-DSTAGE1_LEANC_CC={self['c'].cc}")
        return args

    def setup_dependent_build_environment(
        self, env: EnvironmentModifications, dependent_spec: Spec
    ) -> None:
        # dependents link with the wrapper of Spack, for the RPATHs of their dependencies
        env.set("LEAN_CC", dependent_spec.package.module.spack_cc)

    def test_hello(self):
        """compile a program with lean and leanc, and run it"""
        with open("Hello.lean", "w") as f:
            f.write('def main : IO Unit := IO.println s!"hello {6 * 7}"\n')
        lean = which(self.prefix.bin.lean, required=True)
        lean("-c", "Hello.c", "Hello.lean")
        leanc = which(self.prefix.bin.leanc, required=True)
        leanc("-o", "hello", "Hello.c")
        hello = which("./hello", required=True)
        assert "hello 42" in hello(output=str)
