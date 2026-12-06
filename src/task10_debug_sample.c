#include <stdio.h>

__declspec(dllexport) volatile int first = 7;
__declspec(dllexport) volatile int second = 5;
__declspec(dllexport) volatile int total = 0;

__declspec(dllexport) int add_numbers(int left, int right)
{
    return left + right;
}

__declspec(dllexport) int main(void)
{
    total = add_numbers(first, second);

    printf("sum=%d\n", total);
    return total == 12 ? 0 : 1;
}
