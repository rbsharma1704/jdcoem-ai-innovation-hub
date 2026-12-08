/* Pure C sensor conversion helper tested off-target via Unity C tests (SWE-IOT-501) */
#include <stdint.h>

int mv_to_celsius_x100(int millivolts) {
    if (millivolts < 0) return -9999;
    /* TMP36 sensor: 500mV offset at 0C, 10mV per degree C */
    return (millivolts - 500) * 10;
}
