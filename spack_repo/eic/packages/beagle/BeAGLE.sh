#!/bin/sh
# BeAGLE, with the FLUKA that is at $fluka when it runs: set BEAGLE_FLUKA
# for a FLUKA installation elsewhere.
#
#   BeAGLE < input.inp > logfile
#
# FLUKA opens its data files (nuclear.bin, dnr.dat, ...) in the working
# directory and nowhere else: they are linked there if they are missing.

fluka="${BEAGLE_FLUKA:-@FLUKA@}"
supported="@FLUKA_VERSION@"

if [ ! -e "$fluka/lib/libfluka.so" ] || [ ! -d "$fluka/data" ]; then
    cat >&2 <<EOF
BeAGLE: no FLUKA at $fluka

BeAGLE uses FLUKA for the evaporation and break-up of the nuclear remnant.
FLUKA cannot be distributed with BeAGLE: you have to register and download
it yourself, at https://fluka.cern (version $supported, the .tgz for
GNU/Linux and gfortran 9 or later).

  1. Unpack FLUKA, for example to \$HOME/fluka$supported
  2. Make its shared library:  beagle-link-fluka \$HOME/fluka$supported
  3. Tell BeAGLE where it is, in one of two ways:
     - set BEAGLE_FLUKA to that directory, where it is visible when
       BeAGLE runs (the home directory is, in eic-shell):
         export BEAGLE_FLUKA=\$HOME/fluka$supported
     - or have that directory at @FLUKA@.
       In a container this is a bind mount, for example with eic-shell:
         SINGULARITY_OPTIONS="--bind \$HOME/fluka$supported:@FLUKA@" ./eic-shell
       (APPTAINER_BINDPATH is not passed on by every version of eic-shell.)
EOF
    exit 1
fi

# A program that is built for the common blocks of one version of FLUKA
# does not run with another: the results would be wrong without any error.
version=$(sed -n 's/^Version: *\([^ ]*\).*/\1/p' "$fluka/Version.tag" 2>/dev/null)
if [ "$version" != "$supported" ] && [ -z "$BEAGLE_ANY_FLUKA" ]; then
    cat >&2 <<EOF
BeAGLE: the FLUKA at $fluka is version '$version', this BeAGLE is
built for the common blocks of version $supported. With different common
blocks the results are wrong. Set BEAGLE_ANY_FLUKA=1 to run regardless.
EOF
    exit 1
fi

for file in "$fluka"/data/*; do
    name=$(basename "$file")
    if [ ! -e "$name" ] && [ ! -L "$name" ]; then
        ln -s "$file" "$name" || exit 1
    fi
done

# fitpar.dat, the shadowing maps and the quenching weights of PyQM
: "${BEAGLESYS:=@PREFIX@/share/beagle}"
export BEAGLESYS

# The PDF sets of LHAPDF 5 (cteq6ll.LHpdf and the EPS09 grids) are not
# installed with BeAGLE
if [ -z "$LHAPATH" ]; then
    for sets in "@LHAPDF5@/share/lhapdf/PDFsets" \
        /cvmfs/sft.cern.ch/lcg/external/lhapdfsets/5.9.1/share/PDFsets; do
        if [ -e "$sets/cteq6ll.LHpdf" ]; then
            LHAPATH=$sets
            export LHAPATH
            break
        fi
    done
fi
if [ -z "$LHAPATH" ]; then
    echo "BeAGLE: LHAPATH is not set, and the PDF sets of LHAPDF 5 are not" >&2
    echo "on /cvmfs/sft.cern.ch: steering cards with MSTP(52)=2 will fail." >&2
fi

# BeAGLE is linked to a libfluka.so without FLUKA in it
LD_LIBRARY_PATH="$fluka/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export LD_LIBRARY_PATH

exec "@PREFIX@/libexec/beagle/BeAGLE" "$@"
