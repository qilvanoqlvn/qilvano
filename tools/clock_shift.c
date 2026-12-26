// Test helper, preloaded into test programs only: moves the calendar clock forward by CLOCK_SHIFT seconds.
// The functional tests build chains that start at the genesis time and must lie in the past.
// Monotonic clocks and sleeps are untouched.
// Build: gcc -shared -fPIC -O2 -o clock_shift.so tools/clock_shift.c
#define _GNU_SOURCE
#include <pthread.h>
#include <stdlib.h>
#include <sys/syscall.h>
#include <sys/time.h>
#include <time.h>
#include <unistd.h>
#include <dlfcn.h>

static long shift(void)
{
    static long value = -1;
    if (value < 0) { const char* s = getenv("CLOCK_SHIFT"); value = s ? atol(s) : 0; }
    return value;
}

int clock_gettime(clockid_t id, struct timespec* ts)
{
    static int (*real)(clockid_t, struct timespec*);
    if (!real) real = dlvsym(RTLD_NEXT, "clock_gettime", "GLIBC_2.17");
    const int r = real ? real(id, ts) : syscall(SYS_clock_gettime, id, ts);
    if (r == 0 && (id == CLOCK_REALTIME || id == CLOCK_REALTIME_COARSE)) ts->tv_sec += shift();
    return r;
}

int gettimeofday(struct timeval* restrict tv, void* restrict tz)
{
    struct timespec ts;
    (void)tz;
    clock_gettime(CLOCK_REALTIME, &ts);
    tv->tv_sec = ts.tv_sec; tv->tv_usec = ts.tv_nsec / 1000;
    return 0;
}

time_t time(time_t* out)
{
    struct timespec ts;
    clock_gettime(CLOCK_REALTIME, &ts);
    if (out) *out = ts.tv_sec;
    return ts.tv_sec;
}

// Deadlines given on the calendar clock are absolute, so move them back for the kernel.
int pthread_cond_timedwait(pthread_cond_t* restrict c, pthread_mutex_t* restrict m, const struct timespec* restrict t)
{
    static int (*real)(pthread_cond_t*, pthread_mutex_t*, clockid_t, const struct timespec*);
    if (!real) real = dlsym(RTLD_NEXT, "pthread_cond_clockwait");
    struct timespec d = *t;
    d.tv_sec -= shift();
    return real(c, m, CLOCK_REALTIME, &d);
}
