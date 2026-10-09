/***************************************************************************//**
 *   @file   app_clocking.c
 *   @brief  Clock setup and initialization routines.
 *   @author Darius Berghe (darius.berghe@analog.com)
 *   Pascal SDR: AD9545 -> AD9528 clock tree of the Pascal board; Xilinx
 *   ZynqMP only (Altera / ZU11EG / FMCOMMS8 branches removed).
********************************************************************************
 * Copyright 2019(c) Analog Devices, Inc.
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
#include <string.h>
#include <stdio.h>
#include <stdlib.h>

#include "app_config.h"
#include "ad9528.h"

#include "no_os_spi.h"
#include "no_os_gpio.h"
#include "no_os_error.h"
#include "no_os_delay.h"
#include "no_os_util.h"

#include "xil_cache.h"
#include "xilinx_spi.h"
#include "clk_axi_clkgen.h"
#include "xilinx_gpio.h"

#include "parameters.h"
#include "adi_hal.h"
#include "app_talise.h"
#include "app_clocking.h"
#include "pascal_ad9545.h"

struct ad9528_dev* clkchip_device;

struct axi_clkgen *rx_clkgen;
struct axi_clkgen *tx_clkgen;
struct axi_clkgen *rx_os_clkgen;

static void pascal_ad9528_out(struct ad9528_channel_spec *ch, uint8_t source)
{
	ch->output_dis = 0;
	ch->driver_mode = DRIVER_MODE_LVDS;
	ch->divider_phase = 0;
	ch->signal_source = source;
}

adiHalErr_t clocking_init(uint32_t rx_div40_rate_hz,
			  uint32_t tx_div40_rate_hz,
			  uint32_t rx_os_div40_rate_hz,
			  uint32_t device_clock_khz,
			  uint32_t lmfc_rate_hz)
{
	int32_t status;
	uint64_t dev_clk, fmc_clk;
	uint32_t sysref;
	uint32_t n;
	int ret;

	struct ad9528_channel_spec ad9528_channels[14];
	struct ad9528_init_param ad9528_param;
	struct ad9528_platform_data ad9528_pdata;

	/* AD9545 first: its OUT0A (30.72 MHz HCSL) is the AD9528 REFA */
	status = pascal_ad9545_init();
	if (status) {
		printf("error: pascal_ad9545_init() failed with %d\n", status);
		return ADIHAL_ERR;
	}

	ad9528_param.pdata = &ad9528_pdata;
	ad9528_param.pdata->num_channels = 14;
	ad9528_param.pdata->channels = &ad9528_channels[0];

	status = ad9528_init(&ad9528_param);
	if (status) {
		printf("error: ad9528_init() failed with %d\n", status);
		goto error_0;
	}

	for (unsigned int ch = 0; ch < ad9528_param.pdata->num_channels; ch++) {
		ad9528_channels[ch].channel_num = ch;
		ad9528_channels[ch].output_dis = 1;
	}

	pascal_ad9528_out(&ad9528_channels[DEV_CLK], SOURCE_VCO);
	pascal_ad9528_out(&ad9528_channels[FMC_CLK], SOURCE_VCO);
	pascal_ad9528_out(&ad9528_channels[DEV_SYSREF], SOURCE_SYSREF_VCO);
	pascal_ad9528_out(&ad9528_channels[FMC_SYSREF], SOURCE_SYSREF_VCO);

	ad9528_param.pdata->spi3wire = 0;
	ad9528_param.pdata->vcxo_freq = 122880000;
	/* REFA = AD9545 HCSL, AC-coupled into the differential receiver */
	ad9528_param.pdata->refa_en = 1;
	ad9528_param.pdata->refa_diff_rcv_en = 1;
	ad9528_param.pdata->refa_r_div = 1;
	/* REFB / REFBB are tied to GND through 100 nF on this board */
	ad9528_param.pdata->refb_en = 0;
	/*
	 * CVHD-950X: 3.3 V HCMOS into VCXO_IN (pin 11), VCXO_IN_N AC-grounded.
	 * A 3.3 Vpp swing must not reach the differential receiver (1.8 V max
	 * per pin), so: single-ended CMOS receiver on the positive input.
	 */
	ad9528_param.pdata->osc_in_diff_en = 0;
	ad9528_param.pdata->osc_in_cmos_neg_inp_en = 0;
	ad9528_param.pdata->pll1_feedback_div = 4;
	ad9528_param.pdata->pll1_feedback_src_vcxo = 0; /* VCO */
	ad9528_param.pdata->pll1_charge_pump_current_nA = 5000;
	ad9528_param.pdata->pll1_bypass_en = 0;
	/* VCO 122.88 MHz * 3 * 10 = 3686.4 MHz; M1 = 3 -> 1228.8 MHz */
	ad9528_param.pdata->pll2_vco_div_m1 = 3;
	ad9528_param.pdata->pll2_n2_div = 10;
	ad9528_param.pdata->pll2_r1_div = 1;
	ad9528_param.pdata->pll2_charge_pump_current_nA = 805000;
	ad9528_param.pdata->pll2_bypass_en = false;
	ad9528_param.pdata->sysref_src = SYSREF_SRC_INTERNAL;
	ad9528_param.pdata->sysref_pattern_mode = SYSREF_PATTERN_CONTINUOUS;
	ad9528_param.pdata->sysref_req_en = true;
	ad9528_param.pdata->sysref_nshot_mode = SYSREF_NSHOT_4_PULSES;
	ad9528_param.pdata->sysref_req_trigger_mode = SYSREF_LEVEL_HIGH;
	ad9528_param.pdata->rpole2 = RPOLE2_900_OHM;
	ad9528_param.pdata->rzero = RZERO_1850_OHM;
	ad9528_param.pdata->cpole1 = CPOLE1_16_PF;
	ad9528_param.pdata->stat0_pin_func_sel = 0x1; /* PLL1 & PLL2 Locked */
	ad9528_param.pdata->stat1_pin_func_sel = 0x7; /* REFA Correct */

	struct xil_spi_init_param xil_spi_param = {
		.type = SPI_PS,
#ifdef SDT
		.base_addr = XPAR_XSPIPS_0_BASEADDR,
#endif
	};
	struct xil_gpio_init_param xil_gpio_param = {
		.type = GPIO_PS,
#ifdef SDT
		.base_addr = XPAR_XGPIOPS_0_BASEADDR,
#endif
		.device_id = GPIO_DEVICE_ID,
	};
	struct axi_clkgen_init rx_clkgen_init = {
		"rx_clkgen",
		RX_CLKGEN_BASEADDR,
		device_clock_khz * 1000
	};
	struct axi_clkgen_init tx_clkgen_init = {
		"tx_clkgen",
		TX_CLKGEN_BASEADDR,
		device_clock_khz * 1000
	};
	struct axi_clkgen_init rx_os_clkgen_init = {
		"rx_os_clkgen",
		RX_OS_CLKGEN_BASEADDR,
		device_clock_khz * 1000
	};

	/* SN74AXC4T774 + 74LVC1G125 level shifters: keep SCLK <= 10 MHz */
	struct no_os_spi_init_param clkchip_spi_init_param = {
		.device_id = 0,
		.max_speed_hz = 10000000,
		.mode = NO_OS_SPI_MODE_0,
		.chip_select = CLK_CS,
		.platform_ops = &xil_spi_ops,
		.extra = &xil_spi_param
	};
	ad9528_param.spi_init = clkchip_spi_init_param;

	struct no_os_gpio_init_param clkchip_gpio_init_param = {
		.number = CLK_RESETB_GPIO,
		.platform_ops = &xil_gpio_ops,
		.extra = &xil_gpio_param
	};
	ad9528_param.gpio_resetb = &clkchip_gpio_init_param;

	status = ad9528_setup(&clkchip_device, ad9528_param);
	if (status < 0) {
		printf("error: ad9528_setup() failed with %d\n", status);
		goto error_1;
	}

	dev_clk = ad9528_clk_round_rate(clkchip_device, DEV_CLK,
					device_clock_khz * 1000);
	fmc_clk = ad9528_clk_round_rate(clkchip_device, FMC_CLK,
					device_clock_khz * 1000);

	if (dev_clk > 0 && fmc_clk == dev_clk &&
	    (dev_clk / 1000) == device_clock_khz) {
		ad9528_clk_set_rate(clkchip_device, DEV_CLK, dev_clk);
		ad9528_clk_set_rate(clkchip_device, FMC_CLK, fmc_clk);
	} else {
		printf("Requesting device clock %u failed got %u\n",
		       device_clock_khz * 1000, (uint32_t)dev_clk);
		goto error_1;
	}

	/*
	 * DEV_SYSREF and FMC_SYSREF share the SYSREF K divider, so one
	 * set_rate covers both. Prefer LMFC / PASCAL_SYSREF_LMFC_DIV, else the
	 * slowest integer sub-multiple of LMFC the K divider can produce.
	 */
	sysref = ad9528_clk_round_rate(clkchip_device, DEV_SYSREF,
				       lmfc_rate_hz / PASCAL_SYSREF_LMFC_DIV);
	if (!adrv9009_check_sysref_rate(lmfc_rate_hz, sysref)) {
		for (n = 64; n > 0; n--) {
			sysref = ad9528_clk_round_rate(clkchip_device, DEV_SYSREF,
						       lmfc_rate_hz / n);
			if (adrv9009_check_sysref_rate(lmfc_rate_hz, sysref))
				break;
		}
		if (n == 0) {
			printf("Could not find suitable SYSREF rate for LMFC of %u\n",
			       lmfc_rate_hz);
			goto error_1;
		}
	}
	ret = ad9528_clk_set_rate(clkchip_device, DEV_SYSREF, sysref);
	if (ret) {
		printf("Failed to set SYSREF rate to %u Hz: %d\n", sysref, ret);
		goto error_1;
	}
	printf("AD9528: DEV_CLK %u Hz, SYSREF %u Hz (LMFC %u Hz)\n",
	       (uint32_t)dev_clk, sysref, lmfc_rate_hz);

#ifndef ADRV9008_2
	status = axi_clkgen_init(&rx_clkgen, &rx_clkgen_init);
	if (status != 0) {
		printf("error: %s: axi_clkgen_init() failed\n", rx_clkgen_init.name);
		goto error_1;
	}
#endif
#ifndef ADRV9008_1
	status = axi_clkgen_init(&tx_clkgen, &tx_clkgen_init);
	if (status != 0) {
		printf("error: %s: axi_clkgen_init() failed\n", tx_clkgen_init.name);
		goto error_2;
	}
	status = axi_clkgen_init(&rx_os_clkgen, &rx_os_clkgen_init);
	if (status != 0) {
		printf("error: %s: axi_clkgen_init() failed\n", rx_os_clkgen_init.name);
		goto error_3;
	}
#endif
#ifndef ADRV9008_2
	status = axi_clkgen_set_rate(rx_clkgen, rx_div40_rate_hz);
	if (status != 0) {
		printf("error: %s: axi_clkgen_set_rate() failed\n", rx_clkgen->name);
		goto error_4;
	}
#endif
#ifndef ADRV9008_1
	status = axi_clkgen_set_rate(tx_clkgen, tx_div40_rate_hz);
	if (status != 0) {
		printf("error: %s: axi_clkgen_set_rate() failed\n", tx_clkgen->name);
		goto error_4;
	}
	status = axi_clkgen_set_rate(rx_os_clkgen, rx_os_div40_rate_hz);
	if (status != 0) {
		printf("error: %s: axi_clkgen_set_rate() failed\n", rx_os_clkgen->name);
		goto error_4;
	}
#endif

	return ADIHAL_OK;

error_4:
#ifndef ADRV9008_1
	axi_clkgen_remove(rx_os_clkgen);
error_3:
	axi_clkgen_remove(tx_clkgen);
error_2:
#endif
#ifndef ADRV9008_2
	axi_clkgen_remove(rx_clkgen);
#endif
error_1:
	ad9528_remove(clkchip_device);
error_0:
	pascal_ad9545_remove();
	return ADIHAL_ERR;
}

void clocking_deinit(void)
{
#ifndef ADRV9008_1
	axi_clkgen_remove(rx_os_clkgen);
	axi_clkgen_remove(tx_clkgen);
#endif
#ifndef ADRV9008_2
	axi_clkgen_remove(rx_clkgen);
#endif
	ad9528_remove(clkchip_device);
	pascal_ad9545_remove();
}
