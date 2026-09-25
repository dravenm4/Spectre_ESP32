/* Touch/display bring-up only. No wireless, SD, keyboard or GNSS tasks. */
#include <stdio.h>
#include "bsp/esp32_p4_platform.h"
#include "esp_log.h"
#include "lvgl.h"

static unsigned counts[4];
static void corner_pressed(lv_event_t *event)
{
    unsigned index = (unsigned)(uintptr_t)lv_event_get_user_data(event);
    ++counts[index];
    char message[48];
    snprintf(message, sizeof(message), "Corner %u: %u", index + 1, counts[index]);
    lv_obj_t *button = lv_event_get_target(event);
    lv_label_set_text(lv_obj_get_child(button, 0), message);
    ESP_LOGI("SPECTRE", "TOUCH corner=%u count=%u", index + 1, counts[index]);
}

void app_main(void)
{
    bsp_display_cfg_t config = {
        .lv_adapter_cfg = ESP_LV_ADAPTER_DEFAULT_CONFIG(),
        .rotation = ESP_LV_ADAPTER_ROTATE_90,
        .tear_avoid_mode = ESP_LV_ADAPTER_TEAR_AVOID_MODE_TRIPLE_PARTIAL,
        .touch_flags = { .swap_xy = 0, .mirror_x = 0, .mirror_y = 0 }
    };
    lv_display_t *display = bsp_display_start_with_config(&config);
    if (!display) { ESP_LOGE("SPECTRE", "Display initialization failed"); return; }
    if (!bsp_display_lock(-1)) { ESP_LOGE("SPECTRE", "LVGL lock failed"); return; }
    lv_obj_t *screen = lv_screen_active();
    lv_obj_set_style_bg_color(screen, lv_color_hex(0x101820), 0);
    lv_obj_set_style_text_color(screen, lv_color_hex(0xE8EFF4), 0);
    lv_obj_set_style_text_font(screen, &lv_font_montserrat_24, 0);
    lv_obj_t *title = lv_label_create(screen);
    lv_label_set_text(title, "SPECTRE-P4\nDisplay + touch check\nTap each numbered corner");
    lv_obj_set_style_text_align(title, LV_TEXT_ALIGN_CENTER, 0);
    lv_obj_center(title);
    const lv_align_t positions[] = {LV_ALIGN_TOP_LEFT, LV_ALIGN_TOP_RIGHT,
                                    LV_ALIGN_BOTTOM_LEFT, LV_ALIGN_BOTTOM_RIGHT};
    for (unsigned i = 0; i < 4; ++i) {
        lv_obj_t *button = lv_button_create(screen);
        lv_obj_set_size(button, 240, 100);
        lv_obj_align(button, positions[i], (i & 1) ? -20 : 20, (i & 2) ? -20 : 20);
        lv_obj_t *label = lv_label_create(button);
        lv_label_set_text_fmt(label, "Corner %u: 0", i + 1);
        lv_obj_center(label);
        lv_obj_add_event_cb(button, corner_pressed, LV_EVENT_CLICKED, (void *)(uintptr_t)i);
    }
    ESP_LOGI("SPECTRE", "DISPLAY logical size=%ld x %ld; rotation=90",
             (long)lv_display_get_horizontal_resolution(display),
             (long)lv_display_get_vertical_resolution(display));
    bsp_display_unlock();
    ESP_ERROR_CHECK(bsp_display_backlight_on());
}
