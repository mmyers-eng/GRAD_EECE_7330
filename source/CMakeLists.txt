cmake_minimum_required(VERSION 3.20)
project(embedded_app C CXX ASM)


set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
add_compile_options(
  -g3
  -gdwarf-4
  -O0
  -fdebug-prefix-map=/workspace=.
  -ffile-prefix-map=/workspace=.
)

#Select the bsp based on command line input
#ex cmake -B build -DBSP=stm32f446
set(BSP "stm32_qemu" CACHE STRING "Target BSP to build (stm32_qemu or stm32f446)")
set_property(CACHE BSP PROPERTY STRINGS "stm32_qemu" "stm32f446")

if(BSP STREQUAL "stm32_qemu")
  add_subdirectory(bsp/stm32_qemu)
  set(BSP_NAME "stm32_qemu")
elseif(BSP STREQUAL "stm32f446")
  add_subdirectory(bsp/stm32f446)
  set(BSP_NAME "stm32f446")
else()
    message(FATAL_ERROR "Unsupported BSP='${BSP}'. Expected 'stm32f446' or 'stm32_qemu'.")
endif()



#target_link_libraries(${PROJECT_NAME}.elf PRIVATE bsp)




#Tensorflow lite micro
#TFLM must be pre built using the build_lib.sh script
set(PREBUILT_TFLM_PATH "${CMAKE_SOURCE_DIR}/lib/microlite/libtensorflow-microlite.a")
set(TFLM_INCLUDE_DIR "${CMAKE_SOURCE_DIR}/tflite-micro")

message(STATUS "Configuring prebuilt Microlite: ${PREBUILT_TFLM_PATH}")
add_library(microlite_prebuilt STATIC IMPORTED GLOBAL)
set_target_properties(microlite_prebuilt PROPERTIES
  IMPORTED_LOCATION ${PREBUILT_TFLM_PATH}
  INTERFACE_INCLUDE_DIRECTORIES ${TFLM_INCLUDE_DIR}
)

set(APP_INCLUDES "${CMAKE_CURRENT_SOURCE_DIR}/app")
set(TFLM_DIR "${CMAKE_CURRENT_SOURCE_DIR}/tflite-micro")
set(TFLM_DOWNLOADS "${TFLM_INCLUDE_DIR}/tensorflow/lite/micro/tools/make/downloads/")

# SINE Model Sources
set(SINE_MODEL_DIR "${CMAKE_CURRENT_SOURCE_DIR}/models/sinewave/source/")
set(SINE_MODEL_DATA_SOURCES
  ${SINE_MODEL_DIR}/hello_world_int8_model_data.cc
  ${SINE_MODEL_DIR}/hello_world_float_model_data.cc
  app/MLInterface.cpp
  app/AppSine.cpp
)

# IMG Model Sources
set(IMG_MODEL_DIR "${CMAKE_CURRENT_SOURCE_DIR}/models/image_class/source/")
set(IMG_MODEL_DATA_SOURCES
  ${IMG_MODEL_DIR}/ic_model_quant_data.cc
  ${IMG_MODEL_DIR}/cifar_9779_deer_int8_hwc.c
  app/ImageClassML.cpp
  app/AppImg.cpp
  )

add_executable(${PROJECT_NAME}.elf
  app/main.cpp
  app/PacketFrame.cpp
  app/Parser.cpp
  app/SerialUtil.cpp
  ${IMG_MODEL_DATA_SOURCES}
  #${SINE_MODEL_DATA_SOURCES}
)

# Compile defs required by TFLM
target_compile_definitions(${PROJECT_NAME}.elf PRIVATE
  TF_LITE_STATIC_MEMORY
  TF_LITE_DISABLE_X86_NEON
  KERNELS_OPTIMIZED_FOR_SPEED
  TF_LITE_MCU_DEBUG_LOG
  CPU_M4=1
  ARMCM4)

target_include_directories(${PROJECT_NAME}.elf PRIVATE
  ${APP_INCLUDES}
  ${IMG_MODEL_DIR}
 # ${SINE_MODEL_DIR}  
  ${TFLM_INCLUDE_DIR}
  ${TFLM_DOWNLOADS}/flatbuffers/include
  ${TFLM_DOWNLOADS}/gemmlowp
  ${TFLM_DOWNLOADS}/kissfft
  ${TFLM_TEST_DIR}
)

target_link_libraries(${PROJECT_NAME}.elf PUBLIC bsp_lib microlite_prebuilt )


# Use linker file
# nostartfiles prevents the libc start files from being added.
# we use a custom startup.s
target_link_options(${PROJECT_NAME}.elf PRIVATE
#  -nostartfiles
  --specs=nosys.specs
  #TODO Remove when TFML microprint error is fixed
  -Wl,--allow-multiple-definition 
  "-Wl,-Map=${CMAKE_CURRENT_BINARY_DIR}/qemu_app.map"
)

if(BSP STREQUAL "stm32_qemu")
target_link_options(${PROJECT_NAME}.elf PRIVATE
  -nostartfiles)
endif()

# Output size after build
# This will be important as models and TF features can
# bloat up the image size.
add_custom_command(TARGET ${PROJECT_NAME}.elf POST_BUILD
    COMMAND ${CMAKE_SIZE} $<TARGET_FILE:${PROJECT_NAME}.elf>
)

