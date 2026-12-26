#!/usr/bin/env bash
# Run Bitcoin Core's functional tests on Qilvano: functional-tests.sh [--shipped] [test_runner options or scripts]
# Default: a separate copy in ~/qilvano-functional, built with tests/functional/test-build.patch, because
#   the upstream tests assume a 50-coin regtest reward and some start networks that Qilvano refuses.
#   That copy is for tests only: never install or distribute it.
# --shipped: the normal build made by build-linux.sh in ~/qilvano. Tests that need 50 coins or a refused network fail there.
# The clock is shifted by 60 days (tools/clock_shift.c) because test chains start at the genesis time.
# feature_fee_estimation.py compares file dates, which are not shifted: it runs separately with the real clock.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="$HOME/qilvano-functional"
if [ "${1:-}" = --shipped ]; then
  shift; B="$HOME/qilvano/build"; reward=5
else
  B="$W/build"; reward=50
  export CCACHE_BASEDIR="$W" CCACHE_NOHASHDIR=1
  rm -rf "$W/src"; mkdir -p "$W/src"
  tar -C "$ROOT/qilvano-core" --exclude=.git -cf - . | tar -C "$W/src" -xf -
  patch -d "$W/src" -p1 < "$ROOT/tests/functional/test-build.patch"
  cmake -S "$W/src" -B "$B" -G Ninja -DCMAKE_BUILD_TYPE=Release -DENABLE_IPC=OFF -DBUILD_GUI=OFF -DBUILD_TESTS=OFF \
    -DBUILD_TX=ON -DBUILD_UTIL=ON -DBUILD_WALLET_TOOL=ON -DINSTALL_MAN=OFF
  cmake --build "$B" -j "${JOBS:-3}"
fi
mkdir -p "$W/tmp"
gcc -shared -fPIC -O2 -o "$W/clock_shift.so" "$ROOT/tools/clock_shift.c"
cd "$B"
run() { # run SHIFT RESULTS options...
  local shift_by=$1 results=$2; shift 2
  LD_PRELOAD="$W/clock_shift.so" CLOCK_SHIFT=$shift_by QILVANO_REGTEST_REWARD=$reward \
    python3 test/functional/test_runner.py --jobs="${JOBS:-3}" --timeout-factor=2 --tmpdirprefix="$W/tmp" \
    --resultsfile="$W/$results" "$@"
}
status=0
case " $* " in
  *.py*) run "${CLOCK_SHIFT:-5184000}" results.csv "$@" || status=$? ;; # only the named scripts
  *) run "${CLOCK_SHIFT:-5184000}" results.csv --exclude=feature_fee_estimation.py "$@" || status=$?
     run 0 results-fee.csv feature_fee_estimation.py || status=$? ;;
esac
exit $status
