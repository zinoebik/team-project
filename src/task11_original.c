#include <stdio.h>

// Operands and the result are global so they are easy to inspect in WinDbg.
__declspec(dllexport) volatile int first = 7;
__declspec(dllexport) volatile int second = 5;
__declspec(dllexport) volatile int total = 0;

// Return the sum of the two operands.
__declspec(dllexport) int add_numbers(int left, int right)
{
    return left + right;
}

// Calculate the result, print it, and report whether it matches 12.
__declspec(dllexport) int main(void)
{
    total = add_numbers(first, second);

    printf("sum=%d\n", total);
    return total == 12 ? 0 : 1;
}
