#include "driver_gpio.h"
#include "stm32f4xx_nucleo.h"
#include "gpio.h"
void gpio_init(void)
{
        /* Initialize all configured peripherals */
	MX_GPIO_Init();
	/* Initialize leds */
	BSP_LED_Init(LED2);
	/* init button */
	BSP_PB_Init(BUTTON_USER, BUTTON_MODE_EXTI);
	/* -- Sample board code to switch on leds ---- */
	BSP_LED_On(LED2);
}
