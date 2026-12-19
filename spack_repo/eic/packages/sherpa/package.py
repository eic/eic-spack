from spack_repo.builtin.packages.sherpa.package import Sherpa as BuiltinSherpa

from spack.package import *


class Sherpa(BuiltinSherpa):
    __doc__ = BuiltinSherpa.__doc__

    version("master", branch="master")
    # A commit of the master branch (3.1.x), with the numbers of git describe (v3.0.0-804-...)
    # after 3.0.99, to sort after the 3.0 releases and before 3.1.
    version("3.0.99-804-g2e5834078", commit="2e58340784275a695103c17fb78080eb0bbcc79c")
    # The latest release stays the default, not the commit of master above
    version(
        "3.0.5",
        sha256="6c3804d48e1955ee82f713b3d3ffd16b013a9912752f488aab0ba6c1b1634288",
        preferred=True,
    )
    # The branch of the 3.0 releases. It sorts before 3.0.0.
    version("3.0.x", branch="rel-3-0-x")

    # Minimum bias events (EVENT_TYPE: MinimumBias) with a beam spectrum (EPA, for
    # photoproduction):
    #
    # 3.0: AMISIC has no cross section for the varying beam energy and accepts no event,
    # and the event loop has no limit on retries: the run never ends. Stop with an error.
    patch("minbias_variable_s.patch", when="@3.0:3.0.5")

    # master: the run ends, but the photon has the energy of the beam lepton in every event.
    # Sample the beam energies as for the diffractive event types, with the non-diffractive
    # cross section (not confirmed by the authors, not upstream).
    patch("minbias_epa.patch", when="@=3.0.99-804-g2e5834078")

    # CMAKE_CXX_STANDARD is 17 on master
    conflicts("cxxstd=11", when="@3.0.99:")
    conflicts("cxxstd=14", when="@3.0.99:")
