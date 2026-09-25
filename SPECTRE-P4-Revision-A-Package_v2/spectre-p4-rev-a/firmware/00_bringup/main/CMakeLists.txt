idf_component_register(SRCS "main.c" INCLUDE_DIRS "."
    REQUIRES esp_psram esp_driver_gpio esp_driver_sdmmc sdmmc fatfs esp_timer spi_flash)
