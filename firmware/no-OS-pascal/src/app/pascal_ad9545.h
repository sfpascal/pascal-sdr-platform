/***************************************************************************//**
 *   @file   pascal_ad9545.h
 *   @brief  Pascal SDR AD9545 reference-clock bring-up.
 *
 *   REFA = rubidium 10 MHz (single-ended, AC-coupled, priority 0);
 *   REFAA is unused
 *   REFB = GNSS PPS 1 Hz (single-ended 1.8 V CMOS, priority 16)
 *   Automatic priority-based, revertive switching (gap >= 8, DS Table 59 /
 *   "Revertive and Nonrevertive Reference Switching"). Both lost -> OCXO
 *   holdover. OUT0A = 30.72 MHz HCSL -> AD9528 REFA.
*******************************************************************************/
#ifndef PASCAL_AD9545_H_
#define PASCAL_AD9545_H_

#include <stdint.h>

int32_t pascal_ad9545_init(void);
int32_t pascal_ad9545_remove(void);

#endif /* PASCAL_AD9545_H_ */
