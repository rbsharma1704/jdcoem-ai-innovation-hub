/* Off-target C tests for sensor_math.c (runs locally without hardware!) */
#include <assert.h>
#include <stdio.h>
#include "sensor_math.c"

int main(void) {
    assert(mv_to_celsius_x100(750) == 2500);   /* 25.00 C */
    assert(mv_to_celsius_x100(500) == 0);      /* 0.00 C */
    assert(mv_to_celsius_x100(-10) == -9999);  /* invalid voltage guard */
    printf("All 3 sensor C unit tests PASSED!\n");
    return 0;
}
