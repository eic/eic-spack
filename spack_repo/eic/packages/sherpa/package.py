from spack_repo.builtin.packages.sherpa.package import Sherpa as BuiltinSherpa

from spack.package import *


class Sherpa(BuiltinSherpa):
    __doc__ = BuiltinSherpa.__doc__

    # The master branch (3.1.x), named as git describe names the commit. It sorts between
    # 3.0.0 and 3.0.1: version ranges do not tell it from the 3.0 releases.
    version("3.0.0-804-g2e5834078", commit="2e58340784275a695103c17fb78080eb0bbcc79c")

    # Minimum bias events (EVENT_TYPE: MinimumBias) with a beam spectrum (EPA, for
    # photoproduction):
    #
    # 3.0.x: AMISIC has no cross section for the varying beam energy and accepts no event,
    # and the event loop has no limit on retries: the run never ends. Stop with an error.
    for _version in ("3.0.0", "3.0.1", "3.0.2", "3.0.3", "3.0.4", "3.0.5"):
        patch("minbias_variable_s.patch", when=f"@={_version}")

    # master: the run ends, but the photon has the energy of the beam lepton in every event.
    # Sample the beam energies as for the diffractive event types, with the non-diffractive
    # cross section (not confirmed by the authors, not upstream).
    patch("minbias_epa.patch", when="@=3.0.0-804-g2e5834078")

    # CMAKE_CXX_STANDARD is 17 on master
    conflicts("cxxstd=11", when="@=3.0.0-804-g2e5834078")
    conflicts("cxxstd=14", when="@=3.0.0-804-g2e5834078")
