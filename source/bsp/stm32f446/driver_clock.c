#include "driver_clock.h"
extern void SystemClock_Config(void);
void clock_init(void)
{
	SystemClock_Config();
}
