#ifndef ENCODER_H
#define ENCODER_H

#include <stdbool.h>
#include <stdint.h>

void encoder_init(void);
int8_t encoder_get_delta(void);
typedef enum {
    ENC_BTN_NONE,
    ENC_BTN_CLICK,      /* pressed and released (reported on release) */
    ENC_BTN_LONG,       /* held for 3 s (reported once, while still held) */
} enc_button_t;

enc_button_t encoder_button_poll(void);

#endif
