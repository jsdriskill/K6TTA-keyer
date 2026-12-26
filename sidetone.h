#ifndef SIDETONE_H
#define SIDETONE_H

#include <stdbool.h>
#include <stdint.h>

/* Local sidetone: a sine wave on PIN_SIDETONE_PWM, made by PWM used as a
 * one-pin DAC. keyer_set_sidetone() / keyer_update_sidetone_freq() (keyer.h)
 * are implemented in sidetone.c. */
void sidetone_init(void);
void sidetone_service(void);        /* call often from the main loop (core 0) */

/* Volume of the local sidetone (speaker and headphones; the USB audio sidetone
 * is not affected): 0 = off, then 3 dB steps up to VOLUME_MAX = full swing.
 * Takes effect at once, also while a tone is sounding. */
void sidetone_set_volume(uint8_t level);

/* Sound the tone for ms milliseconds at the current volume, so a volume change
 * can be heard. Plays even when the sidetone is switched off in setup, never
 * keys the transmitter, and merges with keyed elements. 0 = stop now. */
void sidetone_preview(uint32_t ms);

/* The PWM wrap interrupt handler: one call = one output sample. Public only so
 * the host-side tests can drive it. */
void sidetone_sample_isr(void);

#define SIDETONE_PWM_WRAP   2047u   /* 11 bit steps, about 61 kHz carrier and sample rate */

#endif
