# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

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
