/***************************************************************************//**
 *   @file   adrv9009/src/devices/adi_hal/parameters.h
 *   @brief  Platform dependent parameters.
 *   @author DBogdan (dragos.bogdan@analog.com)
 *   Pascal SDR: XAZU4EV ZynqMP board only. EMIO numbering follows the ADI
 *   ZCU102 ADRV9009 system_top (EMIO bit n -> GPIO 78 + n) so headless_arm.c
 *   and the Pascal PL (firmware/hdl/pl) agree on every control pin.
********************************************************************************
 * Copyright 2018(c) Analog Devices, Inc.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions are met:
 *
 * 1. Redistributions of source code must retain the above copyright notice,
 *    this list of conditions and the following disclaimer.
 *
 * 2. Redistributions in binary form must reproduce the above copyright notice,
 *    this list of conditions and the following disclaimer in the documentation
 *    and/or other materials provided with the distribution.
 *
 * 3. Neither the name of Analog Devices, Inc. nor the names of its
 *    contributors may be used to endorse or promote products derived from this
 *    software without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY ANALOG DEVICES, INC. “AS IS” AND ANY EXPRESS OR
 * IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO
 * EVENT SHALL ANALOG DEVICES, INC. BE LIABLE FOR ANY DIRECT, INDIRECT,
 * INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
 * LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA,
 * OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
 * LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
 * NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE,
 * EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
*******************************************************************************/
#ifndef _PARAMETERS_H_
#define _PARAMETERS_H_

#include "app_config.h"
#include "xparameters.h"

#ifndef PLATFORM_ZYNQMP
#error "Pascal SDR overlay supports PLATFORM_ZYNQMP only"
#endif

#define GPIO_DEVICE_ID			XPAR_PSU_GPIO_0_DEVICE_ID

/* PS SPI0 routed through EMIO: SS0 = AD9528, SS1 = ADRV9009 */
#define CLK_CS				0
#define ADRV_CS				1

#define PASCAL_EMIO_BASE		78
#define PASCAL_EMIO(n)			(PASCAL_EMIO_BASE + (n))

#define TRX_A_RESETB_GPIO		PASCAL_EMIO(52)	/* 130 */
#define TRX_A_TEST_GPIO			PASCAL_EMIO(53)
#define TRX_A_RX2_ENABLE_GPIO		PASCAL_EMIO(54)
#define TRX_A_RX1_ENABLE_GPIO		PASCAL_EMIO(55)
#define TRX_A_TX2_ENABLE_GPIO		PASCAL_EMIO(56)
#define TRX_A_TX1_ENABLE_GPIO		PASCAL_EMIO(57)
#define SYSREF_REQ_GPIO			PASCAL_EMIO(58)	/* 136 */
#define CLK_RESETB_GPIO			PASCAL_EMIO(59)	/* 137 */
#define DAC_FIFO_BYPASS_GPIO		PASCAL_EMIO(60)	/* 138 */
#define CLK_STATUS0_GPIO		PASCAL_EMIO(61)	/* AD9528 STATUS0: PLL1&PLL2 lock */
#define CLK_STATUS1_GPIO		PASCAL_EMIO(62)	/* AD9528 STATUS1: REFA correct */

/* AD9545 on PS I2C0 (MIO14/15), M4/M5/M6 straps -> 0x4A */
#define AD9545_I2C_DEVICE_ID		XPAR_XIICPS_0_DEVICE_ID
#define AD9545_I2C_ADDR			0x4A

/* OCXO LDO enable, PS MIO28, 4.7k pull-down (default off) */
#define OCXO_EN_GPIO			28
#define OCXO_STARTUP_MS			200

#define RX_CLKGEN_BASEADDR		XPAR_AXI_ADRV9009_RX_CLKGEN_BASEADDR
#define TX_CLKGEN_BASEADDR		XPAR_AXI_ADRV9009_TX_CLKGEN_BASEADDR
#define RX_OS_CLKGEN_BASEADDR		XPAR_AXI_ADRV9009_RX_OS_CLKGEN_BASEADDR

#define RX_JESD_BASEADDR		XPAR_AXI_ADRV9009_RX_JESD_RX_AXI_BASEADDR
#define TX_JESD_BASEADDR		XPAR_AXI_ADRV9009_TX_JESD_TX_AXI_BASEADDR
#define RX_OS_JESD_BASEADDR		XPAR_AXI_ADRV9009_RX_OS_JESD_RX_AXI_BASEADDR

#define RX_XCVR_BASEADDR		XPAR_AXI_ADRV9009_RX_XCVR_BASEADDR
#define TX_XCVR_BASEADDR		XPAR_AXI_ADRV9009_TX_XCVR_BASEADDR
#define RX_OS_XCVR_BASEADDR		XPAR_AXI_ADRV9009_RX_OS_XCVR_BASEADDR

#ifdef XPAR_AXI_ADRV9009_CORE_BASEADDR
#define RX_CORE_BASEADDR		XPAR_AXI_ADRV9009_CORE_BASEADDR
#define TX_CORE_BASEADDR		XPAR_AXI_ADRV9009_CORE_BASEADDR + 0x4000
#define RX_OS_CORE_BASEADDR		XPAR_AXI_ADRV9009_CORE_BASEADDR + 0x8000
#else
#define RX_CORE_BASEADDR		XPAR_RX_ADRV9009_TPL_CORE_ADC_TPL_CORE_BASEADDR
#define TX_CORE_BASEADDR		XPAR_TX_ADRV9009_TPL_CORE_DAC_TPL_CORE_BASEADDR
#define RX_OS_CORE_BASEADDR		XPAR_RX_OS_ADRV9009_TPL_CORE_ADC_TPL_CORE_BASEADDR
#endif

#define RX_DMA_BASEADDR			XPAR_AXI_ADRV9009_RX_DMA_BASEADDR
#define TX_DMA_BASEADDR			XPAR_AXI_ADRV9009_TX_DMA_BASEADDR
#define RX_OS_DMA_BASEADDR		XPAR_AXI_ADRV9009_RX_OS_DMA_BASEADDR

#define DDR_MEM_BASEADDR		XPAR_DDR_MEM_BASEADDR
#define ADC_DDR_BASEADDR		DDR_MEM_BASEADDR + 0x800000
#define DAC_DDR_BASEADDR		DDR_MEM_BASEADDR + 0xA000000

/* Console: PS UART0 (MIO18/19, TC2050) */
#define UART_DEVICE_ID			XPAR_XUARTPS_0_DEVICE_ID
#define UART_BAUDRATE			921600
#define UART_IRQ_ID			XPAR_XUARTPS_0_INTR

#endif
