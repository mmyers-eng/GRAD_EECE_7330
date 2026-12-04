#include "driver_uart.h"
#include "stm32f446xx.h"
#include "driver_cpu.h"
#include "driver_clock.h"
#include "driver_gpio.h"

void init_bsp()
{
	__disable_irq();
	HAL_Init();
	clock_init();
	uart_init();
	gpio_init();  
	__enable_irq();
}
