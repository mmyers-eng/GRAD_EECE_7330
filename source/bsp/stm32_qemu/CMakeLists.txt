add_library(bsp_lib STATIC
  ./startup.s
  ./syscalls.c
  ./driver_bsp.c
  ./driver_uart.c
  ./driver_cpu.c
  ./tfml_microprint_port.c #temporarily needed to deal with TFML microprint bug
)

set(VENDOR_DIR ${CMAKE_CURRENT_SOURCE_DIR}/../common/vendor)
set(VENDOR_INCLUDES
  ${VENDOR_DIR}/cmsis-device-f4/Include/
  ${VENDOR_DIR}/cmsis_5/CMSIS/Core/Include/)

target_include_directories(bsp_lib PUBLIC
  ${CMAKE_CURRENT_SOURCE_DIR}
  ${VENDOR_INCLUDES}
)

#target_compile_options(bsp_lib PUBLIC
#  -mcpu=cortex-m4+nofp
#  -mthumb
#  -mfpu=fpv4-sp-d16
#  -mfloat-abi=soft
#  -mlittle-endian)

#target_link_options(bsp_lib PUBLIC
#  -T${CMAKE_CURRENT_SOURCE_DIR}/linker.ld
#  -nostartfiles
#  --specs=nosys.specs
#)
