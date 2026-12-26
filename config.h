#ifndef CONFIG_H
#define CONFIG_H

#include <stdint.h>
#include <stdbool.h>
#include "hardware/i2c.h"

#define PIN_PADDLE_DIT     2
#define PIN_PADDLE_DASH    3
#define PIN_TX_KEY         4
#define PIN_SIDETONE_PWM   5

/* Stored-message buttons: active low, internal pull-ups */
#define PIN_MSG1           9
#define PIN_MSG2           10
#define PIN_MSG3           11

/* A and B are swapped relative to the prototype: the PCB wires the
 * encoder the other way round, so this keeps clockwise = increase. */
#define PIN_ENC_A          7
#define PIN_ENC_B          6
#define PIN_ENC_SW         8

/* Quadrature transitions per physical detent (click). Most mechanical
 * encoders (e.g. EC11 with 20 detents) give 4; some give 2 (rests at both
 * 00 and 11) or 1. If one click moves the value by N, set this to N. */
#ifndef ENC_STEPS_PER_DETENT
#define ENC_STEPS_PER_DETENT 4
#endif

#define I2C_PORT           i2c0
#define PIN_I2C_SDA        12
#define PIN_I2C_SCL        13
#define SSD1306_ADDR       0x3C

#define MSG_SLOTS    3
#define MSG_MAX_LEN  32

typedef enum {
    KEYER_MODE_IAMBIC_B = 0,
    KEYER_MODE_IAMBIC_A,
    KEYER_MODE_ULTIMATE,
    KEYER_MODE_BUG,
    KEYER_MODE_STRAIGHT
} KeyerMode;

/* VBand (hamradio.solutions/vband) over the USB keyboard interface */
#define VBAND_OFF     0    /* no keystrokes */
#define VBAND_KEYED   1    /* the keyer's output as Left Ctrl: set VBand to straight key */
#define VBAND_PADDLE  2

/* Local sidetone volume (not the USB audio sidetone, which is always full level) */
#define VOLUME_MAX     12   /* top step = full swing; each step down is 3 dB, so step 1 is -33 dB */    /* raw paddles, dit = Left Ctrl, dah = Right Ctrl: set VBand to iambic */

typedef struct __attribute__((packed)) {
    uint8_t  magic;
    uint8_t  wpm;
    uint8_t  sidetone_en;
    uint16_t sidetone_freq;
    uint8_t  weighting;
    uint8_t  dash_ratio;
    uint8_t  mode;
    uint8_t  paddle_swap;
    uint8_t  autospace;
    uint8_t  first_extension;
    uint8_t  show_text;         /* 1 = decoded text on the main screen, 0 = speed only. This byte held the
                                   sidetone volume (1..10) in older saves, so anything but 0 reads as on. */
    char     messages[MSG_SLOTS][MSG_MAX_LEN];   /* stored messages: NUL-terminated unless full; empty = first byte 0 */
    uint8_t  vband;             /* VBAND_OFF / VBAND_KEYED / VBAND_PADDLE (USB keyboard Ctrl keys). Added after the
                                   messages so older saves keep them; erased flash (0xFF) reads as off. */
    uint8_t  volume;            /* speaker/headphone volume: 0 = off, 1..VOLUME_MAX-1 in 3 dB steps, VOLUME_MAX = full
                                   swing. Added after vband; erased flash (0xFF) reads as max, the old fixed level. */
} ConfigSettings;

extern ConfigSettings sys_config;

#endif
