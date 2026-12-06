#include <windows.h>
#include <stdio.h>
#include <stddef.h>

__declspec(dllexport) volatile int v1 = 7;
__declspec(dllexport) volatile int v2 = 5;
__declspec(dllexport) volatile int v3 = 0;

static const unsigned char guard_data[] = {7, 5, 12};

__declspec(dllexport) int f1(int p1, int p2)
{
    int t = p1 + p2;
    int q = 0;

    for (int k = 0; k < 2; ++k) {
        q += k - k;
    }

    return t + q;
}

static unsigned int data_checksum(void)
{
    unsigned int value = 2166136261u;

    for (size_t i = 0; i < sizeof(guard_data); ++i) {
        value = (value ^ guard_data[i]) * 16777619u;
    }

    return value;
}

static void print_integrity_diagnostic(void)
{
    if (data_checksum() == 0x17f5684fu) {
        puts("integrity diagnostic: data unchanged");
    } else {
        puts("integrity diagnostic: data differs; execution continues");
    }
}

static void print_timing_diagnostic(void)
{
    LARGE_INTEGER frequency;
    LARGE_INTEGER start;
    LARGE_INTEGER end;

    if (!QueryPerformanceFrequency(&frequency) || frequency.QuadPart == 0 ||
        !QueryPerformanceCounter(&start)) {
        puts("timing diagnostic unavailable");
        return;
    }

    volatile int probe = f1(7, 5);
    if (!QueryPerformanceCounter(&end)) {
        puts("timing diagnostic unavailable");
        return;
    }

    (void)probe;
    double elapsed_ms =
        (double)(end.QuadPart - start.QuadPart) * 1000.0 / (double)frequency.QuadPart;
    printf("timing diagnostic: %.3f ms\n", elapsed_ms);
    if (elapsed_ms > 500.0) {
        puts("timing anomaly indicator; execution continues");
    }
}

__declspec(dllexport) int main(void)
{
    int d = IsDebuggerPresent();

    print_integrity_diagnostic();
    print_timing_diagnostic();
    v3 = f1(v1, v2);
    if (d != 0) {
        puts("debugger detected");
    } else {
        puts("debugger not detected");
    }

    printf("sum=%d\n", v3);
    return v3 != 12 ? 1 : 0;
}
