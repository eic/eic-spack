#!/bin/sh
# Make lib/libfluka.so in an installation of FLUKA, for BeAGLE.
#
#   beagle-link-fluka <FLUKA directory>
#
# FLUKA is distributed as static libraries. BeAGLE is built without FLUKA
# and loads this shared library when it runs: the part of FLUKA behind the
# routines that BeAGLE calls, for the evaporation and break-up of nuclei.
# Needs gfortran, version 9 or later: the libraries of FLUKA are built with
# it and cannot be linked by another compiler, so FC is not used (it can
# name another one, flang in the eic containers). Set BEAGLE_GFORTRAN for
# a gfortran with another name.

set -e

fluka=$1
if [ -z "$fluka" ] || [ ! -f "$fluka/lib/libfluka.a" ]; then
    echo "usage: $(basename "$0") <FLUKA directory, with lib/libfluka.a>" >&2
    exit 1
fi
fluka=$(cd "$fluka" && pwd)

gfortran="${BEAGLE_GFORTRAN:-gfortran}"
if ! "$gfortran" --version 2>/dev/null | grep -q "GNU Fortran"; then
    echo "$(basename "$0"): '$gfortran' is not found or is not GNU Fortran." >&2
    echo "The libraries of FLUKA are built with gfortran and need it to be linked:" >&2
    echo "set BEAGLE_GFORTRAN to a gfortran, version 9 or later." >&2
    exit 1
fi

# the static libraries by path: -lfluka would find the output file
libs=""
for flag in $("$fluka/bin/fluka-config" --lib); do
    archive="$fluka/lib/lib${flag#-l}.a"
    if [ -f "$archive" ]; then
        libs="$libs $archive"
    else
        libs="$libs $flag"
    fi
done

undefined=""
for symbol in @ENTRY_POINTS@; do
    undefined="$undefined -Wl,-u,$symbol"
done

# shellcheck disable=SC2086
"$gfortran" -shared -o "$fluka/lib/libfluka.so" -Wl,-soname,libfluka.so \
    $undefined -Wl,--no-undefined $libs

# an entry point that is not in the libraries is not a link error
if command -v nm >/dev/null; then
    for symbol in @ENTRY_POINTS@; do
        if ! nm -D --defined-only "$fluka/lib/libfluka.so" | grep -q " $symbol\$"; then
            echo "$fluka/lib/libfluka.so does not define $symbol" >&2
            exit 1
        fi
    done
fi

echo "$fluka/lib/libfluka.so: FLUKA $(sed -n 's/^Version: *//p' "$fluka/Version.tag")"
