#include "driver_uart.h"
#include <sys/stat.h>
#include <stdint.h>
#include <unistd.h>

#include "usart.h"
#include "stm32f4xx_ll_usart.h"
#include <stdbool.h>
#include <stdint.h>


extern void uart_process_rx(const uint8_t rx_byte);
extern UART_HandleTypeDef huart1;

static bool init_done = false;
static uint8_t rx_byte = 0;
void uart_init(void) 
{
	if(!init_done)
	{
		MX_USART1_UART_Init();
		HAL_UART_Receive_IT(&huart1, &rx_byte, 1);
		init_done = true;
	}

}

void uart_print_char(char c)
{
	if(init_done)
	{
		HAL_UART_Transmit(&huart1,
				  &c, sizeof(c),
				  100);
	}
}


void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
	if (huart->Instance == USART1)
	{
		uint8_t byte = rx_byte;
		uart_process_rx(byte);
		HAL_UART_Receive_IT(&huart1, &rx_byte, 1);
	}
}

int _write(int file, char *ptr, int len)
{
    int rtn = -1;
    // Check if the stream is stdout (1) or stderr (2)
    if (file == STDOUT_FILENO || file == STDERR_FILENO)
    {
	    for(int idx = 0; idx < len; idx++)
	    {
		    uart_print_char(ptr[idx]);
	    }
	    rtn = len;
    }
    return rtn;
}
