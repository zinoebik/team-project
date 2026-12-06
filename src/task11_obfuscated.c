#include <windows.h>
#include <stdio.h>

__declspec(dllexport) volatile int v1 = 7;
__declspec(dllexport) volatile int v2 = 5;
__declspec(dllexport) volatile int v3 = 0;

__declspec(dllexport) int f1(int p1, int p2)
{
    int t = p1 + p2;
    int q = 0;

    for (int k = 0; k < 2; ++k) {
        q += k - k;
    }

    return t + q;
}

__declspec(dllexport) int main(void)
{
    int d = IsDebuggerPresent();

    v3 = f1(v1, v2);
    if (d != 0) {
        puts("debugger detected");
    } else {
        puts("debugger not detected");
    }

    printf("sum=%d\n", v3);
    return v3 != 12 ? 1 : 0;
}
