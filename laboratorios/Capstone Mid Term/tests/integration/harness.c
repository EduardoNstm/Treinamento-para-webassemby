#include <stdio.h>

extern long mini_program(void);

int main(void) {
    printf("%ld\n", mini_program());
    return 0;
}
