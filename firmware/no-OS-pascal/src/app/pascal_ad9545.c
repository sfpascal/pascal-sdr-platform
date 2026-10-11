/***************************************************************************//**
 *   @file   pascal_ad9545.c
 *   @brief  Pascal SDR AD9545 reference-clock bring-up.
 *
 *   Board facts (hardware/kicad/tools/pages/p04.py, p11.py):
 *   - System clock: Rakon ROM1490X OCXO 38.88 MHz, 3.3 V CMOS attenuated and
 *     AC-coupled into XOA; XOB AC-grounded; no doubler. OCXO LDO is gated by
 *     OCXO_EN (PS MIO28, default off).
 *   - I2C0 @ 0x4A (M4 = 1 -> I2C, M5 = 0, M6 = 1). RESET has only a pull-up.
 *   - REFA: rubidium 10 MHz through the pi attenuator and 100 nF in
 *     single-ended AC-coupled mode; REFAA is unused.  The previous
 *     differential transformer path is DNP because differential AC mode is
 *     specified only above 10.24 MHz.
 *   - REFB: GNSS PPS through 1.00k/1.21k divider (about 1.81 V from
 *     a 3.3 V source); REFBB NC.
 *   - OUT0A/OUT0AA: HCSL, 49.9 R to GND, AC-coupled to AD9528 REFA.
 *
 *   Loop bandwidths are starting values; tune on the bench against the
 *   OCXO / Rb / F9P noise crossover.
*******************************************************************************/
#include <stdio.h>
#include <stdbool.h>

#include "ad9545.h"
#include "no_os_clk.h"
#include "no_os_i2c.h"
#include "no_os_gpio.h"
#include "no_os_delay.h"
#include "no_os_error.h"

#include "xilinx_i2c.h"
#include "xilinx_gpio.h"

#include "parameters.h"
#include "pascal_ad9545.h"

#define PASCAL_RB_FREQ_HZ	10000000ULL
#define PASCAL_PPS_FREQ_HZ	1ULL
#define PASCAL_OCXO_FREQ_HZ	38880000U
/* APLL0 VCO 2949.12 MHz (2424..3232 MHz); PLL0 rate is VCO / 2 */
#define PASCAL_PLL0_RATE_HZ	1474560000ULL
/* Q0A = 2949.12 MHz / 96 */
#define PASCAL_Q0A_RATE_HZ	30720000ULL

#define PASCAL_REFA		0
#define PASCAL_REFB		2

static struct ad9545_dev *pascal_ad9545;
static struct no_os_clk_desc *pascal_rb_clk;
static struct no_os_clk_desc *pascal_pps_clk;
static struct no_os_gpio_desc *pascal_ocxo_en;

static int32_t pascal_rb_recalc_rate(struct no_os_clk_desc *hw, uint64_t *rate)
{
	*rate = PASCAL_RB_FREQ_HZ;
	return 0;
}

static int32_t pascal_pps_recalc_rate(struct no_os_clk_desc *hw, uint64_t *rate)
{
	*rate = PASCAL_PPS_FREQ_HZ;
	return 0;
}

static const struct no_os_clk_platform_ops pascal_rb_clk_ops = {
	.clk_recalc_rate = pascal_rb_recalc_rate,
};

static const struct no_os_clk_platform_ops pascal_pps_clk_ops = {
	.clk_recalc_rate = pascal_pps_recalc_rate,
};

static int32_t pascal_ocxo_enable(void)
{
	struct xil_gpio_init_param xil_gpio_param = {
		.type = GPIO_PS,
#ifdef SDT
		.base_addr = XPAR_XGPIOPS_0_BASEADDR,
#endif
		.device_id = GPIO_DEVICE_ID,
	};
	struct no_os_gpio_init_param ocxo_en_param = {
		.number = OCXO_EN_GPIO,
		.platform_ops = &xil_gpio_ops,
		.extra = &xil_gpio_param,
	};
	int32_t ret;

	ret = no_os_gpio_get(&pascal_ocxo_en, &ocxo_en_param);
	if (ret)
		return ret;

	ret = no_os_gpio_direction_output(pascal_ocxo_en, NO_OS_GPIO_HIGH);
	if (ret)
		return ret;

	/* LDO soft-start + oscillator start-up before the sysclk calibration */
	no_os_mdelay(OCXO_STARTUP_MS);

	return 0;
}

static void pascal_ad9545_fill(struct ad9545_init_param *ip)
{
	struct ad9545_dpll_profile *p;
	struct ad9545_ref_in_clk *r;
	struct ad9545_out_clk *o;

	ip->sys_clk.sys_clk_crystal = false;
	ip->sys_clk.sys_clk_freq_doubler = false;
	ip->sys_clk.ref_freq_hz = PASCAL_OCXO_FREQ_HZ;

	/* REFA: Rb 10 MHz single-ended AC, R = 50 -> 200 kHz at the DPLL PFD */
	r = &ip->ref_in_clks[PASCAL_REFA];
	r->ref_used = true;
	r->address = PASCAL_REFA;
	r->mode = AD9545_SINGLE_ENDED;
	r->s_conf = AD9545_AC_COUPLED_IF;
	r->r_div_ratio = 50;
	r->d_tol_ppb = 10000000;
	r->monitor_hyst_scale = 7;
	r->valid_t_ms = 10;
	r->freq_thresh_ps = 2000;
	r->phase_thresh_ps = 2000;
	r->freq_lock_fill_rate = 20;
	r->freq_lock_drain_rate = 20;
	r->phase_lock_fill_rate = 20;
	r->phase_lock_drain_rate = 20;

	/* REFB: GNSS PPS, about 1.81 V CMOS into the 1.8 V DC-coupled receiver */
	r = &ip->ref_in_clks[PASCAL_REFB];
	r->ref_used = true;
	r->address = PASCAL_REFB;
	r->mode = AD9545_SINGLE_ENDED;
	r->s_conf = AD9545_DC_COUPLED_1V8;
	r->r_div_ratio = 1;
	r->d_tol_ppb = 100000;
	r->monitor_hyst_scale = 3;
	r->valid_t_ms = 1000;
	r->freq_thresh_ps = 2000;
	r->phase_thresh_ps = 2000;
	r->freq_lock_fill_rate = 100;
	r->freq_lock_drain_rate = 10;
	r->phase_lock_fill_rate = 100;
	r->phase_lock_drain_rate = 10;

	/* DPLL0 / APLL0 */
	ip->pll_clks[AD9545_PLL0].pll_used = true;
	ip->pll_clks[AD9545_PLL0].address = AD9545_PLL0;

	/* Profile 0.0: Rb, highest priority */
	p = &ip->pll_clks[AD9545_PLL0].profiles[0];
	p->en = 1;
	p->address = 0;
	p->tdc_source = PASCAL_REFA;
	p->priority = 0;
	p->loop_bw_uhz = 100000;
	p->fast_acq_excess_bw = 8;
	p->fast_acq_timeout_ms = 10000;
	p->fast_acq_settle_ms = 1000;

	/*
	 * Profile 0.1: GNSS PPS. Priority gap 16 (>= 8) makes the return to
	 * Rb revertive once REFA is valid again.
	 */
	p = &ip->pll_clks[AD9545_PLL0].profiles[1];
	p->en = 1;
	p->address = 1;
	p->tdc_source = PASCAL_REFB;
	p->priority = 16;
	p->loop_bw_uhz = 50000;
	p->fast_acq_excess_bw = 16;
	p->fast_acq_timeout_ms = 50000;
	p->fast_acq_settle_ms = 10000;

	/* OUT0A: HCSL (current source, 15 mA into 49.9 R legs) */
	o = &ip->out_clks[AD9545_Q0A];
	o->output_used = true;
	o->address = AD9545_Q0A;
	o->output_mode = AD9545_SINGLE_DIV_DIF;
	o->source_current = true;
	o->source_ua = 15000;
}

int32_t pascal_ad9545_init(void)
{
	static struct ad9545_init_param ip;
	struct xil_i2c_init_param xil_i2c_param = {
		.type = IIC_PS,
#ifdef SDT
		.base_addr = XPAR_XIICPS_0_BASEADDR,
#endif
		.device_id = AD9545_I2C_DEVICE_ID,
	};
	struct no_os_i2c_init_param i2c_ip = {
		.device_id = AD9545_I2C_DEVICE_ID,
		.max_speed_hz = 400000,
		.slave_address = AD9545_I2C_ADDR,
		.platform_ops = &xil_i2c_ops,
		.extra = &xil_i2c_param,
	};
	struct no_os_clk_init_param rb_clk_ip = {
		.name = "Ref-A",
		.platform_ops = &pascal_rb_clk_ops,
	};
	struct no_os_clk_init_param pps_clk_ip = {
		.name = "Ref-B",
		.platform_ops = &pascal_pps_clk_ops,
	};
	int32_t ret;

	ret = pascal_ocxo_enable();
	if (ret) {
		printf("AD9545: OCXO_EN failed %d\n", ret);
		return ret;
	}

	ret = no_os_clk_init(&pascal_rb_clk, &rb_clk_ip);
	if (ret)
		return ret;
	ret = no_os_clk_init(&pascal_pps_clk, &pps_clk_ip);
	if (ret)
		goto err_rb;

	pascal_ad9545_fill(&ip);
	ip.comm_type = I2C;
	ip.i2c_init = &i2c_ip;
	ip.spi_init = NULL;
	ip.ref_in_clks[PASCAL_REFA].parent_clk = pascal_rb_clk;
	ip.ref_in_clks[PASCAL_REFB].parent_clk = pascal_pps_clk;

	ret = ad9545_init(&pascal_ad9545, &ip);
	if (ret)
		goto err_pps;

	ret = ad9545_setup(pascal_ad9545);
	if (ret)
		goto err_dev;

	ret = no_os_clk_set_rate(pascal_ad9545->clks[AD9545_CLK_PLL][AD9545_PLL0],
				 PASCAL_PLL0_RATE_HZ);
	if (ret)
		goto err_dev;

	ret = no_os_clk_set_rate(pascal_ad9545->clks[AD9545_CLK_OUT][AD9545_Q0A],
				 PASCAL_Q0A_RATE_HZ);
	if (ret)
		goto err_dev;

	ret = ad9545_calib_aplls(pascal_ad9545);
	if (ret)
		goto err_dev;

	printf("AD9545: OUT0A 30.72 MHz, REFA=Rb(prio 0) REFB=PPS(prio 16)\n");

	return 0;

err_dev:
	printf("AD9545: setup failed %d\n", ret);
	ad9545_remove(pascal_ad9545);
	pascal_ad9545 = NULL;
err_pps:
	no_os_clk_remove(pascal_pps_clk);
	pascal_pps_clk = NULL;
err_rb:
	no_os_clk_remove(pascal_rb_clk);
	pascal_rb_clk = NULL;
	return ret;
}

int32_t pascal_ad9545_remove(void)
{
	if (pascal_ad9545) {
		ad9545_remove(pascal_ad9545);
		pascal_ad9545 = NULL;
	}
	if (pascal_pps_clk) {
		no_os_clk_remove(pascal_pps_clk);
		pascal_pps_clk = NULL;
	}
	if (pascal_rb_clk) {
		no_os_clk_remove(pascal_rb_clk);
		pascal_rb_clk = NULL;
	}
	/* OCXO stays on: the AD9528 keeps tracking the last AD9545 state */

	return 0;
}
