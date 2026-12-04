#include "driver_uart.h"
#include <stdint.h>

#include "main.h"
UART_HandleTypeDef huart1;
extern void uart_process_rx(const uint8_t rx_byte);

void uart_init(void)
{
  huart1.Instance = USART1;
  huart1.Init.BaudRate = 115200;
  huart1.Init.WordLength = UART_WORDLENGTH_8B;
  huart1.Init.StopBits = UART_STOPBITS_1;
  huart1.Init.Parity = UART_PARITY_NONE;
  huart1.Init.Mode = UART_MODE_TX_RX;
  huart1.Init.HwFlowCtl = UART_HWCONTROL_NONE;
  huart1.Init.OverSampling = UART_OVERSAMPLING_16;
  if (HAL_UART_Init(&huart1) != HAL_OK)
  {
	  //Error_Handler();
  }
}

void uart_print_char(char c)
{
        // Wait for TXE (Transmit data register empty)
        while (!(USART1->SR & USART_SR_TXE));
        USART1->DR = c;
}

void USART1_IRQHandler()
{
	if (USART1->SR & USART_SR_RXNE)
	{
                //get the received character from the data register
		char c = (char)(USART1->DR & 0xFF);
                // immediately transmit the received character back (echo)
		//uart_print_char(c);
		uart_process_rx(c);
	}	
}

int uart_get_char(char *c)
{
        // Wait for TXE (Transmit data register empty)
        //while (!(USART1->SR & USART_SR_TXE));
        //USART1->DR = c;
}

void uart_loop_back_test(void)
{

	printf("start loopback \n\r");
	while (1) {
		// 1. Wait until the Receive Data Register Not Empty (RXNE) flag is set
		while (!(USART1->SR & USART_SR_RXNE));
		// 2. Read the received byte (reading DR automatically clears RXNE)
		char c = (char)(USART1->DR & 0xFF);

		// 3. Wait until the Transmit Data Register Empty (TXE) flag is set
		while (!(USART1->SR & USART_SR_TXE));

		// 4. Write the character back out to the Data Register
		USART1->DR = c;
	}

}
