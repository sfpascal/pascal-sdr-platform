# Pascal SDR PS8 configuration (XAZU4EV SFVC784 -1Q) - Vivado 2025.2 batch
set root [expr {[info exists ::env(PASCAL_PS8_OUT)] ? $::env(PASCAL_PS8_OUT) : "D:/pascal-build/ps8"}]
create_project -force pascal_ps8 $root/pascal_ps8 -part xazu4ev-sfvc784-1Q-q
create_bd_design ps
set ps [create_bd_cell -type ip -vlnv xilinx.com:ip:zynq_ultra_ps_e ps8]

set cfg {
  PSU__PSS_REF_CLK__FREQMHZ {33.333}
  PSU_BANK_0_IO_STANDARD {LVCMOS18}
  PSU_BANK_1_IO_STANDARD {LVCMOS18}
  PSU_BANK_2_IO_STANDARD {LVCMOS18}
  PSU_BANK_3_IO_STANDARD {LVCMOS18}

  PSU__QSPI__PERIPHERAL__ENABLE {1}
  PSU__QSPI__PERIPHERAL__MODE {Dual Parallel}
  PSU__QSPI__PERIPHERAL__DATA_MODE {x4}
  PSU__QSPI__PERIPHERAL__IO {MIO 0 .. 12}
  PSU__QSPI__GRP_FBCLK__ENABLE {1}
  PSU__QSPI__GRP_FBCLK__IO {MIO 6}

  PSU__I2C0__PERIPHERAL__ENABLE {1}
  PSU__I2C0__PERIPHERAL__IO {MIO 14 .. 15}
  PSU__I2C1__PERIPHERAL__ENABLE {0}
  PSU__UART0__PERIPHERAL__ENABLE {1}
  PSU__UART0__PERIPHERAL__IO {MIO 18 .. 19}
  PSU__UART1__PERIPHERAL__ENABLE {1}
  PSU__UART1__PERIPHERAL__IO {MIO 20 .. 21}

  PSU__SD0__PERIPHERAL__ENABLE {0}
  PSU__SD1__PERIPHERAL__ENABLE {1}
  PSU__SD1__PERIPHERAL__IO {MIO 39 .. 51}
  PSU__SD1__SLOT_TYPE {SD 3.0}
  PSU__SD1__DATA_TRANSFER_MODE {8Bit}
  PSU__SD1__GRP_CD__ENABLE {1}
  PSU__SD1__GRP_CD__IO {MIO 45}
  PSU__SD1__GRP_WP__ENABLE {1}
  PSU__SD1__GRP_WP__IO {MIO 44}
  PSU__SD1__GRP_POW__ENABLE {1}
  PSU__SD1__GRP_POW__IO {MIO 43}

  PSU__USB0__PERIPHERAL__ENABLE {1}
  PSU__USB0__PERIPHERAL__IO {MIO 52 .. 63}
  PSU__USB__RESET__MODE {Separate MIO Pin}
  PSU__USB__RESET__POLARITY {Active Low}
  PSU__USB0__RESET__ENABLE {1}
  PSU__USB0__RESET__IO {MIO 38}
  PSU__USB1__PERIPHERAL__ENABLE {0}
  PSU__USB3_0__PERIPHERAL__ENABLE {1}
  PSU__USB3_0__PERIPHERAL__IO {GT Lane2}
  PSU__USB0__REF_CLK_SEL {Ref Clk0}
  PSU__USB0__REF_CLK_FREQ {100}

  PSU__PCIE__PERIPHERAL__ENABLE {1}
  PSU__PCIE__DEVICE_PORT_TYPE {Root Port}
  PSU__PCIE__PERIPHERAL__ROOTPORT_IO {MIO 31}
  PSU__PCIE__RESET__POLARITY {Active Low}
  PSU__PCIE__LANE0__ENABLE {1}
  PSU__PCIE__LANE0__IO {GT Lane0}
  PSU__PCIE__LANE1__ENABLE {1}
  PSU__PCIE__LANE1__IO {GT Lane1}
  PSU__PCIE__MAXIMUM_LINK_WIDTH {x2}
  PSU__PCIE__LINK_SPEED {5.0 Gb/s}
  PSU__PCIE__REF_CLK_SEL {Ref Clk0}
  PSU__PCIE__REF_CLK_FREQ {100}

  PSU__SATA__PERIPHERAL__ENABLE {0}
  PSU__USE__M_AXI_GP0 {0}
  PSU__USE__M_AXI_GP1 {0}
  PSU__USE__M_AXI_GP2 {0}
  PSU__ENET0__PERIPHERAL__ENABLE {0}
  PSU__ENET3__PERIPHERAL__ENABLE {1}
  PSU__ENET3__PERIPHERAL__IO {EMIO}
  PSU__ENET3__GRP_MDIO__ENABLE {1}
  PSU__ENET3__GRP_MDIO__IO {EMIO}

  PSU__GPIO0_MIO__PERIPHERAL__ENABLE {1}
  PSU__GPIO1_MIO__PERIPHERAL__ENABLE {1}
  PSU__GPIO2_MIO__PERIPHERAL__ENABLE {1}

  PSU_MIO_22_PULLUPDOWN {pulldown}
  PSU_MIO_31_PULLUPDOWN {pulldown}
  PSU_MIO_38_PULLUPDOWN {pulldown}
  PSU_MIO_39_PULLUPDOWN {pulldown}
  PSU_MIO_43_PULLUPDOWN {pulldown}
}

set d {}
foreach {k v} $cfg { lappend d CONFIG.$k $v }
if {[catch {set_property -dict $d $ps} msg]} {
  puts "DICTERR $msg"
  set errs 0
  foreach {k v} $cfg {
    if {[catch {set_property CONFIG.$k $v $ps} m2]} { puts "CFGERR $k = $v"; incr errs }
  }
  puts "CFG errors: $errs"
} else {
  puts "DICT_OK"
}
set ddr {
  CONFIG.PSU__DDRC__ENABLE {1}
  CONFIG.PSU__DDRC__MEMORY_TYPE {LPDDR 4}
  CONFIG.PSU__DDRC__SPEED_BIN {LPDDR4_2133}
  CONFIG.PSU__CRF_APB__DDR_CTRL__FREQMHZ {1067}
  CONFIG.PSU__DDRC__BUS_WIDTH {32 Bit}
  CONFIG.PSU__DDRC__ECC {Disabled}
  CONFIG.PSU__DDRC__DRAM_WIDTH {32 Bits}
  CONFIG.PSU__DDRC__DEVICE_CAPACITY {16384 MBits}
  CONFIG.PSU__DDRC__RANK_ADDR_COUNT {0}
  CONFIG.PSU__DDRC__BANK_ADDR_COUNT {3}
  CONFIG.PSU__DDRC__ROW_ADDR_COUNT {16}
  CONFIG.PSU__DDRC__COL_ADDR_COUNT {10}
  CONFIG.PSU__DDRC__BG_ADDR_COUNT {NA}
}
if {[catch {set_property -dict $ddr $ps} msg]} { puts "DDRERR $msg" } else { puts "DDR_OK" }

# 批处理不跑时钟求解器（默认 DPLL 1200/3 = 400 MHz 控制器 = LPDDR4-1600）。
# DDR_CTRL 是控制器时钟（接口的 1/2）：DPLL = 33.333 x 64 / 2 = 1066.656 MHz，/2 = 533.328 MHz -> 2133 Mb/s
set_property CONFIG.PSU__OVERRIDE__BASIC_CLOCK {1} $ps
set dclk {
  CONFIG.PSU__CRF_APB__DPLL_CTRL__FBDIV {64}
  CONFIG.PSU__CRF_APB__DPLL_CTRL__DIV2 {1}
  CONFIG.PSU__CRF_APB__DDR_CTRL__DIVISOR0 {2}
}
if {[catch {set_property -dict $dclk $ps} msg]} { puts "DCLKERR $msg" } else { puts "DCLK_OK" }
foreach p [lsort [list_property $ps CONFIG.*SRCSEL]] {
  if {[get_property $p $ps] eq "DPLL"} { puts "DPLL_USER $p" }
}

# AutoDir 实测会让 MIO39 失去 sdio1_sel（变 GPIO），SD1-LS 启动需要硬件 sel，故保持 SD 3.0
set try_autodir 0
set sdok 0
foreach mode [expr {$try_autodir ? {8Bit 4Bit} : {}}] {
  if {![catch {set_property -dict [list CONFIG.PSU__SD1__SLOT_TYPE {SD 3.0 AutoDir} CONFIG.PSU__SD1__DATA_TRANSFER_MODE $mode] $ps}]} {
    puts "SD_AUTODIR_OK $mode"; set sdok 1; break
  }
}
if {$try_autodir && !$sdok} { puts "SD_AUTODIR_FAIL keep SD 3.0" }
foreach k {PSU__DDRC__MEMORY_TYPE PSU__DDRC__SPEED_BIN PSU__CRF_APB__DDR_CTRL__FREQMHZ PSU__CRF_APB__DDR_CTRL__ACT_FREQMHZ PSU__DDRC__DEVICE_CAPACITY PSU__DDRC__DRAM_WIDTH PSU__DDRC__BG_ADDR_COUNT PSU__DDRC__ROW_ADDR_COUNT PSU__SD1__DATA_TRANSFER_MODE PSU__USB0__RESET__IO PSU__PCIE__PERIPHERAL__ROOTPORT_IO} {
  catch {puts "VAL $k = [get_property CONFIG.$k $ps]"}
}

set fp [open $root/ps8_props.txt w]
foreach p [lsort [list_property $ps CONFIG.*]] {
  if {[regexp {PSU__(QSPI|SD1|UART|I2C|USB|PCIE|ENET3|GPIO|DDRC|CRF_APB__DDR|PSS_REF|DP__|SATA)|PSU_BANK_|PSU_MIO_TREE|PULLUPDOWN|DDR_RAM|DDR__INTERFACE|PSU__ACT_DDR|PSU__GT__} $p]} {
    puts $fp "$p = [get_property $p $ps]"
  }
}
close $fp

if {[catch {validate_bd_design} vmsg]} { puts "VALIDATE_FAIL $vmsg" } else { puts "VALIDATE_OK" }
foreach k {PSU__SD1__SLOT_TYPE PSU__SD1__DATA_TRANSFER_MODE PSU__CRF_APB__DDR_CTRL__ACT_FREQMHZ PSU__CRF_APB__DPLL_CTRL__FBDIV PSU__CRF_APB__DDR_CTRL__DIVISOR0 PSU__CRF_APB__ACPU_CTRL__ACT_FREQMHZ PSU__CRF_APB__GPU_REF_CTRL__ACT_FREQMHZ PSU__CRL_APB__SDIO1_REF_CTRL__ACT_FREQMHZ PSU__CRL_APB__QSPI_REF_CTRL__ACT_FREQMHZ PSU__DDR__INTERFACE__FREQMHZ PSU_DDR_RAM_HIGHADDR PSU__PCIE__REF_CLK_FREQ PSU__USB0__REF_CLK_FREQ PSU__GT__LINK_SPEED} {
  catch {puts "POST $k = [get_property CONFIG.$k $ps]"}
}
set per [split [get_property CONFIG.PSU_MIO_TREE_PERIPHERALS $ps] #]
set sig [split [get_property CONFIG.PSU_MIO_TREE_SIGNALS $ps] #]
set fp [open $root/ps8_mio.csv w]
puts $fp "mio,bank,peripheral,signal,pull"
for {set i 0} {$i < 78} {incr i} {
  set bank [expr {$i < 26 ? 500 : ($i < 52 ? 501 : 502)}]
  puts $fp "$i,$bank,[lindex $per $i],[lindex $sig $i],[get_property CONFIG.PSU_MIO_${i}_PULLUPDOWN $ps]"
}
close $fp
save_bd_design
write_bd_tcl -force $root/ps8_bd.tcl
close_project
