/* SPECTRE-P4 first hardware test. Original code, MIT license. */
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include "sdkconfig.h"
#include "esp_chip_info.h"
#include "esp_flash.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_psram.h"
#include "esp_random.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#if CONFIG_SPECTRE_SD_TEST
#include "driver/gpio.h"
#include "driver/sdmmc_host.h"
#include "esp_vfs_fat.h"
#include "sd_pwr_ctrl_by_on_chip_ldo.h"
#include "sdmmc_cmd.h"
#endif

static const char *TAG = "SPECTRE";

static bool psram_probe(void)
{
    const size_t bytes = 1024 * 1024;
    volatile uint32_t *p = heap_caps_malloc(bytes, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    if (!p) {
        ESP_LOGE(TAG, "PSRAM allocation failed");
        return false;
    }
    bool ok = true;
    for (unsigned pass = 0; pass < 2 && ok; ++pass) {
        const uint32_t mask = pass ? 0xa5a5a5a5 : 0x5a5a5a5a;
        for (size_t i = 0; i < bytes / sizeof(*p); ++i) p[i] = (uint32_t)i ^ mask;
        for (size_t i = 0; i < bytes / sizeof(*p); ++i) {
            if (p[i] != ((uint32_t)i ^ mask)) { ok = false; break; }
        }
    }
    heap_caps_free((void *)p);
    ESP_LOGI(TAG, "PSRAM 1 MiB pattern test: %s", ok ? "PASS" : "FAIL");
    return ok;
}

#if CONFIG_SPECTRE_SD_TEST
static bool sd_probe(void)
{
    sd_pwr_ctrl_handle_t power = NULL;
    sdmmc_card_t *card = NULL;
    sd_pwr_ctrl_ldo_config_t ldo = { .ldo_chan_id = 4 };
    esp_err_t err = sd_pwr_ctrl_new_on_chip_ldo(&ldo, &power);
    if (err != ESP_OK) { ESP_LOGE(TAG, "SD LDO4: %s", esp_err_to_name(err)); return false; }
    /* Set output latch before enabling output. GPIO45 is a carrier power gate. */
    gpio_set_level(GPIO_NUM_45, 1);
    gpio_config_t gate = { .pin_bit_mask = 1ULL << 45, .mode = GPIO_MODE_OUTPUT };
    err = gpio_config(&gate);
    if (err != ESP_OK) { sd_pwr_ctrl_del_on_chip_ldo(power); return false; }
    gpio_set_level(GPIO_NUM_45, 0);
    vTaskDelay(pdMS_TO_TICKS(30));
    sdmmc_host_t host = SDMMC_HOST_DEFAULT();
    host.slot = SDMMC_HOST_SLOT_0;
    host.max_freq_khz = SDMMC_FREQ_DEFAULT; /* 20 MHz first test */
    host.pwr_ctrl_handle = power;
    sdmmc_slot_config_t slot = SDMMC_SLOT_CONFIG_DEFAULT();
    slot.width = 4; /* Fixed slot0 IO_MUX: CLK43, CMD44, D0..3 = 39..42. */
    esp_vfs_fat_sdmmc_mount_config_t mount = {
        .format_if_mount_failed = false, .max_files = 2, .allocation_unit_size = 0
    };
    err = esp_vfs_fat_sdmmc_mount("/sd", &host, &slot, &mount, &card);
    bool ok = false;
    if (err != ESP_OK) { ESP_LOGE(TAG, "SD mount: %s (no formatting attempted)", esp_err_to_name(err)); goto done; }
    sdmmc_card_print_info(stdout, card);
    char path[40];
    int fd = -1;
    for (unsigned i = 0; i < 100 && fd < 0; ++i) {
        snprintf(path, sizeof(path), "/sd/SP%06u.TST", (unsigned)(esp_random() % 1000000));
        fd = open(path, O_CREAT | O_EXCL | O_WRONLY, 0600);
        if (fd < 0 && errno != EEXIST) break;
    }
    if (fd < 0) { ESP_LOGE(TAG, "SD create failed: errno=%d", errno); goto unmount; }
    const char payload[] = "SPECTRE-P4 SD integrity probe v1\n";
    ssize_t written = write(fd, payload, sizeof(payload));
    int synced = fsync(fd);
    int closed = close(fd);
    if (written != sizeof(payload) || synced != 0 || closed != 0) goto unmount;
    fd = open(path, O_RDONLY);
    if (fd < 0) goto unmount;
    char data[sizeof(payload)];
    ssize_t count = read(fd, data, sizeof(data));
    closed = close(fd);
    ok = count == sizeof(payload) && closed == 0 && memcmp(data, payload, sizeof(data)) == 0;
    if (ok && unlink(path) != 0) ok = false;
unmount:
    err = esp_vfs_fat_sdcard_unmount("/sd", card);
    if (err != ESP_OK) ok = false;
done:
    gpio_set_level(GPIO_NUM_45, 1);
    sd_pwr_ctrl_del_on_chip_ldo(power);
    ESP_LOGI(TAG, "SD create/sync/read/remove/unmount: %s", ok ? "PASS" : "FAIL");
    return ok;
}
#endif

void app_main(void)
{
    esp_chip_info_t chip;
    esp_chip_info(&chip);
    uint32_t flash = 0;
    esp_err_t flash_status = esp_flash_get_size(NULL, &flash);
    size_t psram = esp_psram_get_size();
    ESP_LOGI(TAG, "SPECTRE-P4 bring-up; IDF %s; silicon rev %u.%u; cores=%u; reset=%d",
             esp_get_idf_version(), chip.revision / 100, chip.revision % 100, chip.cores, esp_reset_reason());
    ESP_LOGI(TAG, "flash=%" PRIu32 " bytes (%s), PSRAM=%u bytes", flash,
             esp_err_to_name(flash_status), (unsigned)psram);
    bool ok = flash_status == ESP_OK && flash == 16U * 1024 * 1024 && psram == 32U * 1024 * 1024;
    if (!ok) ESP_LOGE(TAG, "Memory sizes differ from the selected Waveshare module; stop and check hardware");
    ok = psram_probe() && ok;
#if CONFIG_SPECTRE_SD_TEST
    ok = sd_probe() && ok;
#else
    ESP_LOGI(TAG, "SD test disabled; no external GPIO initialized; no radio driver started");
#endif
    ESP_LOGI(TAG, "BRINGUP %s", ok ? "PASS" : "FAIL");
    for (unsigned n = 1;; ++n) {
        ESP_LOGI(TAG, "heartbeat=%u uptime_ms=%" PRId64 " internal_free=%u psram_free=%u",
                 n, esp_timer_get_time() / 1000,
                 (unsigned)heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT),
                 (unsigned)heap_caps_get_free_size(MALLOC_CAP_SPIRAM));
        vTaskDelay(pdMS_TO_TICKS(5000));
    }
}
