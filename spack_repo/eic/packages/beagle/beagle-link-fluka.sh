#!/bin/sh
# Make lib/libfluka.so in an installation of FLUKA, for BeAGLE.
#
#   beagle-link-fluka <FLUKA directory>
#
# FLUKA is distributed as static libraries. BeAGLE is built without FLUKA
# and loads this shared library when it runs: the part of FLUKA behind the
# routines that BeAGLE calls, for the evaporation and break-up of nuclei.
# Needs gfortran (set FC for another name), version 9 or later.

set -e

fluka=$1
if [ -z "$fluka" ] || [ ! -f "$fluka/lib/libfluka.a" ]; then
    echo "usage: $(basename "$0") <FLUKA directory, with lib/libfluka.a>" >&2
    exit 1
fi
fluka=$(cd "$fluka" && pwd)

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
"${FC:-gfortran}" -shared -o "$fluka/lib/libfluka.so" -Wl,-soname,libfluka.so \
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
