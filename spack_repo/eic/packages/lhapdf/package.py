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
    # "libpython3.X.so.1.0 => not found". Make python a link dependency too.
    depends_on("python", type=("build", "link", "run"), when="+python")
