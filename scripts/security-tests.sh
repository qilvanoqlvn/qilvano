#!/usr/bin/env bash
# Memory checks and fuzzing (Linux, clang with compiler-rt):
#   security-tests.sh asan [ctest options]        unit suites under AddressSanitizer and UndefinedBehaviorSanitizer
#   security-tests.sh tsan [ctest options]        unit suites under ThreadSanitizer (threads using the same data at the same time)
#   security-tests.sh fuzz [SECONDS] [TARGET...]  attack each target with random data for SECONDS (default 30)
# Works in a separate copy in ~/qilvano-security. Inputs found are kept in corpus/, failures in crashes/ and logs/.
# The fuzz program accepts fake proof of work: never use it for anything else.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="${QILVANO_SECURITY_DIR:-$HOME/qilvano-security}"; J="${JOBS:-3}"; K="${1:-}"; [ $# -eq 0 ] || shift
case "$K" in
  fuzz) O=(-DBUILD_FOR_FUZZING=ON -DSANITIZERS=undefined,address,fuzzer) ;;
  asan) O=(-DSANITIZERS=address,undefined -DBUILD_TESTS=ON -DBUILD_GUI=OFF -DINSTALL_MAN=OFF
           -DBUILD_TX=ON -DBUILD_UTIL=ON -DBUILD_WALLET_TOOL=ON) ;;
  tsan) O=(-DSANITIZERS=thread -DBUILD_TESTS=ON -DBUILD_GUI=OFF -DINSTALL_MAN=OFF) ;;
  *) sed -n '2,7p' "$0"; exit 2 ;;
esac
# If memory runs out, Linux stops this work before other programs.
echo 900 > /proc/self/oom_score_adj
mkdir -p "$W/src" "$W/logs" "$W/crashes"
rsync -rlp --checksum --delete --exclude=.git "$ROOT/qilvano-core/" "$W/src/"
export CCACHE_BASEDIR="$W" CCACHE_NOHASHDIR=1
F="-O1 -gline-tables-only -fno-omit-frame-pointer"
cmake -S "$W/src" -B "$W/$K" -G Ninja -DCMAKE_BUILD_TYPE=None -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ \
  -DCMAKE_C_FLAGS="$F" -DCMAKE_CXX_FLAGS="$F" -DENABLE_IPC=OFF "${O[@]}" > "$W/logs/$K-configure.log"
nice -n 10 cmake --build "$W/$K" -j "$J"
S="$W/src/test/sanitizer_suppressions"
export ASAN_OPTIONS=detect_leaks=1:detect_stack_use_after_return=1:check_initialization_order=1:strict_init_order=1
export LSAN_OPTIONS="suppressions=$S/lsan"
export UBSAN_OPTIONS="suppressions=$S/ubsan:print_stacktrace=1:halt_on_error=1:report_error_type=1"
export TSAN_OPTIONS="suppressions=$S/tsan:halt_on_error=1:second_deadlock_stack=1"
if [ "$K" != fuzz ]; then
  exec nice -n 10 ctest --test-dir "$W/$K" -j "$J" --output-on-failure --timeout 1800 "$@"
fi
T="${1:-30}"; [ $# -eq 0 ] || shift
FUZZ_BIN="$W/fuzz/bin/fuzz"; export W T FUZZ_BIN
one() {
  mkdir -p "$W/corpus/$1"; local e=0
  FUZZ=$1 nice -n 10 "$FUZZ_BIN" -max_total_time="$T" -timeout=60 -rss_limit_mb=1500 -print_final_stats=1 \
    -artifact_prefix="$W/crashes/$1-" "$W/corpus/$1" > "$W/logs/fuzz-$1.log" 2>&1 || e=$?
  echo "$1 exit=$e runs=$(sed -n 's/^stat::number_of_executed_units: *//p' "$W/logs/fuzz-$1.log")"
}
export -f one
if [ $# -gt 0 ]; then printf '%s\n' "$@" > "$W/targets.txt"
else WRITE_ALL_FUZZ_TARGETS_AND_ABORT="$W/targets.txt" "$FUZZ_BIN" > /dev/null 2>&1 || true; fi
xargs -a "$W/targets.txt" -P "$J" -I{} bash -c 'one {}' | tee "$W/fuzz-results.txt"
echo "$(grep -c 'exit=0 ' "$W/fuzz-results.txt") targets without failure, $(grep -vc 'exit=0 ' "$W/fuzz-results.txt" || true) with a failure"
! grep -qv 'exit=0 ' "$W/fuzz-results.txt"
