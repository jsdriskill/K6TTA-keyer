/*
 * USB descriptors for the composite device: UAC2 microphone (sidetone mirror),
 * CDC serial (WinKeyer), USB MIDI (key events) and an HID keyboard (VBand).
 *
 * Structure follows the TinyUSB audio_test / cdc_uac2 / midi_test examples
 * (MIT licensed, Copyright (c) 2019 Ha Thach, tinyusb.org).
 *
 * The audio function must come before the MIDI function: TinyUSB offers each
 * interface to its class drivers in a fixed order, and the UAC2 driver has to
 * claim the UAC2 control interface before the MIDI driver sees it.
 */

#include <string.h>

#include "pico/unique_id.h"
#include "pico/usb_reset_interface.h"   /* RESET_INTERFACE_SUBCLASS / _PROTOCOL */
#include "tusb.h"

#include "usb_device.h"

/*
 * A combination of interfaces must have a unique product id, since the PC
 * remembers the driver binding after the first plug-in.
 * Auto ProductID layout bitmap:   AUDIO | MIDI | HID | MSC | CDC
 *
 * 0xCafe is the TinyUSB test vendor id. Replace VID/PID with your own
 * allocation if you distribute this device.
 */
#define _PID_MAP(itf, n)  ((CFG_TUD_##itf) << (n))
/* The HID keyboard was added after 0x4019 was in use (picotool commands and
 * udev rules refer to it), so the PID is kept and bcdDevice is raised
 * instead, which makes Windows read the new interface list. */
#define USB_PID           0x4019

//--------------------------------------------------------------------+
// Device descriptor
//--------------------------------------------------------------------+
static tusb_desc_device_t const desc_device = {
    .bLength            = sizeof(tusb_desc_device_t),
    .bDescriptorType    = TUSB_DESC_DEVICE,
    .bcdUSB             = 0x0200,

    /* Interface Association Descriptors are used (audio, CDC) */
    .bDeviceClass       = TUSB_CLASS_MISC,
    .bDeviceSubClass    = MISC_SUBCLASS_COMMON,
    .bDeviceProtocol    = MISC_PROTOCOL_IAD,
    .bMaxPacketSize0    = CFG_TUD_ENDPOINT0_SIZE,

    .idVendor           = 0xCafe,
    .idProduct          = USB_PID,
    .bcdDevice          = 0x0101,   /* 1.01: HID keyboard added */

    .iManufacturer      = 0x01,
    .iProduct           = 0x02,
    .iSerialNumber      = 0x03,

    .bNumConfigurations = 0x01
};

uint8_t const *tud_descriptor_device_cb(void) {
    return (uint8_t const *)&desc_device;
}

//--------------------------------------------------------------------+
// Configuration descriptor
//--------------------------------------------------------------------+
enum {
    ITF_NUM_AUDIO_CONTROL = 0,   /* audio uses 2 interfaces: 0, 1 */
    ITF_NUM_AUDIO_STREAMING,
    ITF_NUM_CDC,                 /* CDC uses 2 interfaces: 2, 3 */
    ITF_NUM_CDC_DATA,
    ITF_NUM_MIDI,                /* MIDI uses 2 interfaces: 4, 5 */
    ITF_NUM_MIDI_STREAMING,
    ITF_NUM_HID,                 /* HID keyboard (VBand) */
    ITF_NUM_RESET,               /* Raspberry Pi reset interface (picotool) */
    ITF_NUM_TOTAL
};

#define EPNUM_AUDIO_IN    USB_EP_AUDIO_IN
#define EPNUM_CDC_NOTIF   0x82
#define EPNUM_CDC_OUT     0x03
#define EPNUM_CDC_IN      0x83
#define EPNUM_MIDI_OUT    0x04
#define EPNUM_MIDI_IN     0x84
#define EPNUM_HID_IN      0x85

/* Boot keyboard report: modifiers, reserved, six key codes. Only the
 * modifier byte (Left/Right Ctrl) is ever set. */
static uint8_t const desc_hid_report[] = {
    TUD_HID_REPORT_DESC_KEYBOARD()
};

uint8_t const *tud_hid_descriptor_report_cb(uint8_t instance) {
    (void)instance;
    return desc_hid_report;
}

/* Raspberry Pi USB reset interface: a bare vendor interface (no endpoints)
 * that picotool uses to reboot the device into BOOTSEL. Handled by the SDK's
 * pico_usb_reset library. */
#define RESET_ITF_DESC_LEN  9
#define RESET_ITF_DESCRIPTOR(_itfnum, _stridx) \
    RESET_ITF_DESC_LEN, TUSB_DESC_INTERFACE, _itfnum, 0, 0, TUSB_CLASS_VENDOR_SPECIFIC, \
    RESET_INTERFACE_SUBCLASS, RESET_INTERFACE_PROTOCOL, _stridx

#define CONFIG_TOTAL_LEN  (TUD_CONFIG_DESC_LEN + TUD_AUDIO_MIC_ONE_CH_DESC_LEN + \
                           TUD_CDC_DESC_LEN + TUD_MIDI_DESC_LEN + TUD_HID_DESC_LEN + \
                           RESET_ITF_DESC_LEN)

static uint8_t const desc_configuration[] = {
    /* Config number, interface count, string index, total length, attribute, power in mA */
    TUD_CONFIG_DESCRIPTOR(1, ITF_NUM_TOTAL, 0, CONFIG_TOTAL_LEN, 0x00, 100),

    /* Audio: first interface, string index, bytes/sample, bits/sample, EP in, EP size */
    TUD_AUDIO_MIC_ONE_CH_DESCRIPTOR(ITF_NUM_AUDIO_CONTROL, 4,
                                    CFG_TUD_AUDIO_FUNC_1_N_BYTES_PER_SAMPLE_TX,
                                    CFG_TUD_AUDIO_FUNC_1_N_BYTES_PER_SAMPLE_TX * 8,
                                    EPNUM_AUDIO_IN, CFG_TUD_AUDIO_EP_SZ_IN),

    /* CDC: interface, string index, EP notification + size, EP out, EP in, size */
    TUD_CDC_DESCRIPTOR(ITF_NUM_CDC, 5, EPNUM_CDC_NOTIF, 8, EPNUM_CDC_OUT, EPNUM_CDC_IN, 64),

    /* MIDI: interface, string index, EP out, EP in, size */
    TUD_MIDI_DESCRIPTOR(ITF_NUM_MIDI, 6, EPNUM_MIDI_OUT, EPNUM_MIDI_IN, 64),

    /* HID keyboard: interface, string index, boot protocol, report length, EP in, size, 1 ms polling */
    TUD_HID_DESCRIPTOR(ITF_NUM_HID, 8, HID_ITF_PROTOCOL_KEYBOARD, sizeof(desc_hid_report),
                       EPNUM_HID_IN, CFG_TUD_HID_EP_BUFSIZE, 1),

    /* Reset (picotool): interface, string index */
    RESET_ITF_DESCRIPTOR(ITF_NUM_RESET, 7),
};

uint8_t const *tud_descriptor_configuration_cb(uint8_t index) {
    (void)index;
    return desc_configuration;
}

//--------------------------------------------------------------------+
// String descriptors
//--------------------------------------------------------------------+
enum {
    STRID_LANGID = 0,
    STRID_MANUFACTURER,
    STRID_PRODUCT,
    STRID_SERIAL,
    STRID_AUDIO,
    STRID_CDC,
    STRID_MIDI,
    STRID_RESET,
    STRID_HID,
};

static char const *const string_desc_arr[] = {
    (const char[]){0x09, 0x04},   /* 0: English (0x0409) */
    "K6TTA",                      /* 1: manufacturer */
    "Keyer",                      /* 2: product (hosts show "<manufacturer> <product>" = "K6TTA Keyer") */
    NULL,                         /* 3: serial, from the flash unique id */
    "K6TTA Keyer Sidetone",        /* 4: audio function */
    "K6TTA Keyer WinKeyer",        /* 5: CDC serial */
    "K6TTA Keyer MIDI",            /* 6: MIDI */
    "K6TTA Keyer Reset",           /* 7: picotool reset interface */
    "K6TTA Keyer VBand",           /* 8: HID keyboard */
};

static uint16_t desc_str[32 + 1];

uint16_t const *tud_descriptor_string_cb(uint8_t index, uint16_t langid) {
    (void)langid;
    size_t chr_count;

    switch (index) {
        case STRID_LANGID:
            memcpy(&desc_str[1], string_desc_arr[0], 2);
            chr_count = 1;
            break;

        case STRID_SERIAL: {
            char serial[2 * PICO_UNIQUE_BOARD_ID_SIZE_BYTES + 1];
            pico_get_unique_board_id_string(serial, sizeof(serial));
            chr_count = strlen(serial);
            for (size_t i = 0; i < chr_count && i < 32; i++) {
                desc_str[1 + i] = serial[i];
            }
            break;
        }

        default: {
            if (index >= sizeof(string_desc_arr) / sizeof(string_desc_arr[0])) {
                return NULL;
            }
            const char *str = string_desc_arr[index];
            chr_count = strlen(str);
            size_t const max_count = sizeof(desc_str) / sizeof(desc_str[0]) - 1;
            if (chr_count > max_count) {
                chr_count = max_count;
            }
            for (size_t i = 0; i < chr_count; i++) {
                desc_str[1 + i] = str[i];
            }
            break;
        }
    }

    /* first word: length in bytes (incl. header) and descriptor type */
    desc_str[0] = (uint16_t)((TUSB_DESC_STRING << 8) | (2 * chr_count + 2));
    return desc_str;
}
