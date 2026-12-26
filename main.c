#include <stdio.h>
#include "pico/stdlib.h"
#include "config.h"
#include "flash_settings.h"
#include "encoder.h"
#include "textview.h"
#include "display.h"
#include "keyer.h"
#include "messages.h"
#include "winkeyer.h"
#include "usb_device.h"
#include "sidetone.h"

#define DOUBLE_CLICK_MS    400  /* second click within this time of the first = double click */
#define VOLUME_PREVIEW_MS  150  /* tone played at each volume step */

static int clampi(int value, int lo, int hi) {
    if (value < lo) {
        return lo;
    }
    if (value > hi) {
        return hi;
    }
    return value;
}

int main(void) {
    /* Drive the TX key line low before anything slow runs, so the transmitter
     * is never keyed by a floating or pulled-up pin during start-up. */
    gpio_init(PIN_TX_KEY);
    gpio_set_dir(PIN_TX_KEY, GPIO_OUT);
    gpio_put(PIN_TX_KEY, 0);

    /* USB (CDC WinKeyer, audio sidetone, MIDI) runs entirely on core 1. It is
     * started first so core 1 is ready for flash lockout before settings_init()
     * can write defaults to flash on a first boot. */
    usb_start();

    settings_init();
    encoder_init();
    display_init();
    keyer_init();
    msg_init();
    winkeyer_init();
    usb_app_ready();

    bool menu_active = false;
    uint8_t menu_item = 0;
    bool volume_active = false;     /* volume page open (click on the home screen) */
    uint8_t volume_at_open = 0;
    bool click_pending = false;     /* home screen: first click, waiting to see if a second follows */
    uint32_t click_at = 0;
    uint32_t last_ui_update = 0;
    uint8_t last_wpm = sys_config.wpm;

    while (1) {
        keyer_tick();

        int8_t delta = encoder_get_delta();
        enc_button_t button = encoder_button_poll();
        bool click = button == ENC_BTN_CLICK;
        uint32_t now_ms = to_ms_since_boot(get_absolute_time());

        /* Stored-message buttons and editor. While the editor is open it owns
         * the encoder; the click that closes it must not also do anything else. */
        bool was_editing = msg_edit_active();
        msg_service(!menu_active && !volume_active, delta, click);
        if (was_editing || msg_edit_active()) {
            delta = 0;
            click = false;
            click_pending = false;
            button = ENC_BTN_NONE;
        }

        /* Encoder button on the home screen:
         *   click        - open the volume page (after the double-click window)
         *   double click - clear the decoded text; the speed then shows until
         *                  the next character, as at boot
         *   hold 1 s     - open the setup menu
         * In the setup menu and on the volume page a click acts at once. */
        if (button == ENC_BTN_LONG) {
            click_pending = false;
            if (!menu_active && !volume_active) {
                menu_active = true;
                menu_item = 0;
            }
        } else if (click && !menu_active && !volume_active) {
            click = false;
            if (click_pending && (uint32_t)(now_ms - click_at) < DOUBLE_CLICK_MS) {
                click_pending = false;
                textview_reset();
            } else {
                click_pending = true;
                click_at = now_ms;
            }
        }
        if (click_pending && (uint32_t)(now_ms - click_at) >= DOUBLE_CLICK_MS) {
            click_pending = false;
            volume_active = true;
            volume_at_open = sys_config.volume;
            display_volume_view(true);
        }

        if (volume_active) {
            if (delta != 0) {
                sys_config.volume = (uint8_t)clampi((int)sys_config.volume + delta, 0, VOLUME_MAX);
                sidetone_set_volume(sys_config.volume);
                sidetone_preview(sys_config.volume > 0 ? VOLUME_PREVIEW_MS : 0);
                delta = 0;
            }
            if (click) {
                click = false;
                volume_active = false;
                display_volume_view(false);
                sidetone_preview(0);
                if (sys_config.volume != volume_at_open) {
                    settings_save();
                }
            }
        }

        if (delta != 0) {
            if (!menu_active) {
                sys_config.wpm = (uint8_t)clampi((int)sys_config.wpm + delta, 5, 60);
                display_speed_view();
            } else if (menu_item == 0) {
                int mode = ((int)sys_config.mode + delta) % 5;
                if (mode < 0) {
                    mode += 5;
                }
                sys_config.mode = (uint8_t)mode;
            } else if (menu_item == 1) {
                /* Step in 50 Hz. A frequency set by the WinKeyer command
                 * (4000/n Hz) is usually off that grid: the first click snaps
                 * to the next multiple of 50 in the direction turned. */
                int freq = (int)sys_config.sidetone_freq;
                if (delta > 0) {
                    freq = (freq / 50) * 50 + delta * 50;
                } else {
                    freq = ((freq + 49) / 50) * 50 + delta * 50;
                }
                sys_config.sidetone_freq = (uint16_t)clampi(freq, 400, 1200);
                keyer_update_sidetone_freq();
            } else if (menu_item == 2) {
                sys_config.sidetone_en = delta > 0 ? 1 : 0;
            } else if (menu_item == 3) {
                sys_config.weighting = (uint8_t)clampi((int)sys_config.weighting + delta, 10, 90);
            } else if (menu_item == 4) {
                sys_config.dash_ratio = (uint8_t)clampi((int)sys_config.dash_ratio + delta, 20, 40);
            } else if (menu_item == 5) {
                sys_config.paddle_swap = delta > 0 ? 1 : 0;
            } else if (menu_item == 6) {
                sys_config.autospace = delta > 0 ? 1 : 0;
            } else if (menu_item == 7) {
                sys_config.first_extension = (uint8_t)clampi((int)sys_config.first_extension + delta, 0, 25);
            } else if (menu_item == 8) {
                sys_config.show_text = delta > 0 ? 1 : 0;
            } else {
                sys_config.vband = (uint8_t)clampi((int)sys_config.vband + delta, VBAND_OFF, VBAND_PADDLE);
            }
        }

        /* In the setup menu a click steps to the next page; the last one saves and closes. */
        if (click && menu_active) {
            menu_item++;
            if (menu_item >= MENU_ITEM_COUNT) {
                menu_active = false;
                menu_item = 0;
                settings_save();
            }
        }

        /* A speed change from the host (WinKeyer speed command) also shows the
         * speed for a few seconds, like turning the encoder does. */
        if (sys_config.wpm != last_wpm) {
            last_wpm = sys_config.wpm;
            display_speed_view();
        }

        uint32_t now = to_ms_since_boot(get_absolute_time());
        if (now - last_ui_update >= 10) {   /* rebuild the picture */
            last_ui_update = now;
            display_render(menu_active, menu_item);
        }
        display_flush_step();               /* one changed chunk per pass; nothing when up to date */
    }

    return 0;
}
