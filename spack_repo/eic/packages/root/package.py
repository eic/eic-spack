from spack_repo.builtin.packages.root.package import Root as BuiltinRoot

from spack.package import *


class Root(BuiltinRoot):
    __doc__ = BuiltinRoot.__doc__

    version("6.32.14", sha256="dfb5193127ff80ebfa10e6a4dcdf56eeec0eface65fc3de347d853ae9653aeff")
    version("6.32.12", sha256="2e41968aeb0406ee31c30af9c046143099b251846e0839cb04f4e960c7893e19")
    version("6.32.10", sha256="5a896804ec153685e8561adaa4e546b708139c484280aa6713a0a178f5b7f98b")

    # [RF] Declare CudaInterface Deleter specializations
    patch("fix-cuda-deleter-specialization-v6-40.patch", when="@6.32.02:6.40")
    # [ntuple] Support long strings in RMiniFile
    patch(
        "https://github.com/root-project/root/pull/24238.patch?full_index=1",
        sha256="aea7bbeaaffbe14b3a0f141ae59f2fa6221bf3915c094f5fd91f3a7ce5eeb4db",
        when="@6.42.00",
    )
    patch("fix-rminifile-long-strings-v6-40.patch", when="@6.40")
    # [geom] Fix tessellated closure checks after initialization
    patch(
        "https://github.com/root-project/root/pull/22457.patch?full_index=1",
        sha256="67b953213449b57df76ccce374dad4d4e9f3b5158f6c5241c974cd4f0f6b0d47",
        when="@6.40.00",
    )
    # [python] Ensure GIL is held during CPython API call
    patch(
        "https://github.com/root-project/root/pull/22402.patch?full_index=1",
        sha256="684a77195a149cbb683a0e37fbd75f178bd622aeefb26527756613f258c58696",
        when="@6.38.02:6.40.00",
    )
    # [cling] Guard BEFORE in include_directories for external LLVM to avoid
    # cxxabi.h conflict between LLVM libc++abi and GCC runtime headers
    patch(
        "cling-cmake-external-llvm-include-order.patch",
        sha256="f81e01aff35141cbbf1f34864c87dc570b410425a3bcc19b4ce53e6c1de78132",
        when="@6.36: ~builtin_llvm",
    )
    # [metacling] Add missing lock to TCling::Evaluate
    patch(
        "https://github.com/root-project/root/pull/18943.patch?full_index=1",
        sha256="8e822a875124f09c903d53766d5197c4f152463d223a47139d8e4e83b171f25e",
        when="@6.32:6.32.12,6.34:6.34.08,6.36.00",
    )
    # [cling] The LookupHelper routines need the ROOT lock
    patch(
        "https://github.com/root-project/root/pull/18548.patch?full_index=1",
        sha256="deced0c6c7ad8be44757366f8e2b222f0e1a19dc4deed78d07d5a4a672d40d62",
        when="@6.34:6.34.08",
    )
    patch(
        "https://github.com/root-project/root/pull/18830.patch?full_index=1",
        sha256="deced0c6c7ad8be44757366f8e2b222f0e1a19dc4deed78d07d5a4a672d40d62",
        when="@6.32:6.32.12",
    )
    # Apply TFile::k630forwardCompatibility when creating new file if set in rootrc
    patch(
        "https://github.com/root-project/root/pull/17542.patch?full_index=1",
        sha256="0a30cc6f342f38494d62a7aa8bcd7e9de820264aea44c09b1305aae89e61a680",
        when="@6.30:6.32.08,6.34:6.34.02",
    )
    # Fix surface area calculation for TGeoTessellated facets
    patch(
        "https://github.com/wdconinc/root/commit/06db88c70f602c08c97c401b81afcf6adc2eb25e.diff?full_index=1",
        sha256="991905b17d246fb7584309fdeb5720d29a083a1313920562de1de1edb11675a6",
        when="@6.32",
    )
    # Skip overlap checking if a partner is a tessellated shape
    patch(
        "https://github.com/root-project/root/pull/11788.patch?full_index=1",
        sha256="89294c428c679d4850f999df89f83c26a86b2dd410fb0cd3941bda0bca07dc32",
        when="@6.06.00:6.26.10",
    )
    # Allow producing forward compatible file for fBits value
    patch(
        "https://github.com/root-project/root/pull/15006.patch?full_index=1",
        sha256="93673f697bd4c7def71c3e8420b930d59546bc709e9fe6ed23a6dddd82fc104b",
        when="@6.30:6.30.4",
    )

    def check(self):
        pass
