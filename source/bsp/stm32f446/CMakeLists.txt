set(CUBE_DIR ${CMAKE_CURRENT_SOURCE_DIR}/cube)
set(CORE_DIR ${CUBE_DIR}/Core/Src)
set(CORE_INC ${CUBE_DIR}/Core/Inc)
set(CORE_STARTUP_DIR ${CUBE_DIR}/Core/Startup)
set(DRIVERS_DIR ${CUBE_DIR}/Drivers)
set(HAL_DIR ${DRIVERS_DIR}/STM32F4xx_HAL_Driver)

set(HAL_INC ${HAL_DIR}/Inc)
set(HAL_LEGACY_INC ${HAL_INC}/Legacy)
set(CMSIS_DEVICE_INC ${DRIVERS_DIR}/CMSIS/Device/ST/STM32F4xx/Include)
set(CMSIS_INC ${DRIVERS_DIR}/CMSIS/Include)
set(CORE_INC ${CUBE_DIR}/Core/Inc)
set(BSP_DIR ${DRIVERS_DIR}/BSP/STM32F4xx-Nucleo)

set(CORE_SRC
  ${CORE_DIR}/main.c
  ${CORE_DIR}/usart.c
  ${CORE_DIR}/gpio.c
  ${CORE_DIR}/stm32f4xx_hal_msp.c
  ${CORE_DIR}/stm32f4xx_it.c
  ${CORE_DIR}/syscalls.c
  ${CORE_DIR}/sysmem.c
  ${CORE_DIR}/system_stm32f4xx.c
  ${CORE_STARTUP_DIR}/startup_stm32f446retx.s
)

set(HAL_SRC
  ${HAL_DIR}/Src/stm32f4xx_hal.c
  ${HAL_DIR}/Src/stm32f4xx_hal_cortex.c
  ${HAL_DIR}/Src/stm32f4xx_hal_dma.c
  ${HAL_DIR}/Src/stm32f4xx_hal_dma_ex.c
  ${HAL_DIR}/Src/stm32f4xx_hal_exti.c
  ${HAL_DIR}/Src/stm32f4xx_hal_flash.c
  ${HAL_DIR}/Src/stm32f4xx_hal_flash_ex.c
  ${HAL_DIR}/Src/stm32f4xx_hal_flash_ramfunc.c
  ${HAL_DIR}/Src/stm32f4xx_hal_gpio.c
  ${HAL_DIR}/Src/stm32f4xx_hal_pwr.c
  ${HAL_DIR}/Src/stm32f4xx_hal_pwr_ex.c
  ${HAL_DIR}/Src/stm32f4xx_hal_rcc.c
  ${HAL_DIR}/Src/stm32f4xx_hal_rcc_ex.c
  ${HAL_DIR}/Src/stm32f4xx_hal_tim.c
  ${HAL_DIR}/Src/stm32f4xx_hal_tim_ex.c
  ${HAL_DIR}/Src/stm32f4xx_hal_uart.c
)

set(BSP_SRC
  ${BSP_DIR}/stm32f4xx_nucleo.c
)

set(VENDOR_DIR ${CMAKE_CURRENT_SOURCE_DIR}/../common/vendor)
set(VENDOR_INCLUDES
  ${VENDOR_DIR}/cmsis-device-f4/Include/
  ${VENDOR_DIR}/cmsis_5/CMSIS/Core/Include/)

#note: library must be OBJECT not static or the syscalls will not be correctly set.
add_library(bsp_lib OBJECT
  ${CORE_SRC}
  ${HAL_SRC}
  ${BSP_SRC}
  ./driver_bsp.c
  ./driver_clock.c
  ./driver_gpio.c
  ./driver_uart.c
  ./driver_cpu.c
  ./tfml_microprint_port.c #temporarily needed to deal with TFML microprint bug
)
target_include_directories(bsp_lib PUBLIC
  ${HAL_INC}
  ${HAL_LEGACY_INC}
  ${CMSIS_DEVICE_INC}
  ${CMSIS_INC}
  ${CORE_INC}
  ${BSP_DIR}
  ${CMAKE_CURRENT_SOURCE_DIR}
)

target_compile_definitions(bsp_lib PRIVATE
  STM32F446xx
)
target_link_options(bsp_lib PUBLIC
  -T${CUBE_DIR}/STM32F446RETX_FLASH.ld
)
