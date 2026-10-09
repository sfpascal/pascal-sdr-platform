# 在 PS8 BD（ps8_bd.tcl）上加 PL 侧：EMIO GPIO、SPI0 EMIO、PL 时钟/复位、GEM3 EMIO -> GMII-to-RGMII（PG160）
# EMIO GPIO 号与 SPI 片选和 firmware/no-OS-pascal parameters.h 一致（SS0 = AD9528，SS1 = ADRV9009）
set ps [get_bd_cells ps8]
set_property -dict [list \
  CONFIG.PSU__GPIO_EMIO__PERIPHERAL__ENABLE {1} \
  CONFIG.PSU__GPIO_EMIO__PERIPHERAL__IO {95} \
  CONFIG.PSU__SPI0__PERIPHERAL__ENABLE {1} \
  CONFIG.PSU__SPI0__PERIPHERAL__IO {EMIO} \
  CONFIG.PSU__SPI0__GRP_SS1__ENABLE {1} \
  CONFIG.PSU__FPGA_PL0_ENABLE {1} \
  CONFIG.PSU__CRL_APB__PL0_REF_CTRL__FREQMHZ {100} \
  CONFIG.PSU__FPGA_PL1_ENABLE {1} \
  CONFIG.PSU__CRL_APB__PL1_REF_CTRL__FREQMHZ {375} \
  CONFIG.PSU__NUM_FABRIC_RESETS {1} \
] $ps
# GMII-to-RGMII 在 UltraScale+ 上要求 clkin = 375 MHz（IDELAYCTRL 参考）；批处理不跑时钟求解器：IOPLL 1500 MHz / 4
set_property -dict [list \
  CONFIG.PSU__CRL_APB__PL1_REF_CTRL__SRCSEL {IOPLL} \
  CONFIG.PSU__CRL_APB__PL1_REF_CTRL__DIVISOR0 {4} \
  CONFIG.PSU__CRL_APB__PL1_REF_CTRL__DIVISOR1 {1} \
] $ps
puts "PL1_ACT [get_property CONFIG.PSU__CRL_APB__PL1_REF_CTRL__ACT_FREQMHZ $ps]"

set g2r [create_bd_cell -type ip -vlnv xilinx.com:ip:gmii_to_rgmii g2r]
set_property -dict [list CONFIG.SupportLevel {Include_Shared_Logic_in_Core} CONFIG.C_USE_IDELAY_CTRL {true}] $g2r

set rst [create_bd_cell -type ip -vlnv xilinx.com:ip:proc_sys_reset rst_pl0]
connect_bd_net [get_bd_pins ps8/pl_clk0] [get_bd_pins rst_pl0/slowest_sync_clk]
connect_bd_net [get_bd_pins ps8/pl_resetn0] [get_bd_pins rst_pl0/ext_reset_in]

connect_bd_intf_net [get_bd_intf_pins ps8/GMII_ENET3] [get_bd_intf_pins g2r/GMII]
connect_bd_intf_net [get_bd_intf_pins ps8/MDIO_ENET3] [get_bd_intf_pins g2r/MDIO_GEM]
connect_bd_net [get_bd_pins ps8/pl_clk1] [get_bd_pins g2r/clkin]
foreach p {tx_reset rx_reset} {
  if {[llength [get_bd_pins -quiet g2r/$p]]} { connect_bd_net [get_bd_pins rst_pl0/peripheral_reset] [get_bd_pins g2r/$p] }
}

proc new_obj {before after} {
  foreach o $after { if {[lsearch -exact $before $o] < 0} { return $o } }
  error "no new port"
}
proc ext_intf {pin name} {
  set b [get_bd_intf_ports -quiet]
  make_bd_intf_pins_external [get_bd_intf_pins $pin]
  set_property name $name [new_obj $b [get_bd_intf_ports -quiet]]
}
proc ext_pin {pin name} {
  set b [get_bd_ports -quiet]
  make_bd_pins_external [get_bd_pins $pin]
  set_property name $name [new_obj $b [get_bd_ports -quiet]]
}
ext_intf g2r/RGMII rgmii
ext_intf g2r/MDIO_PHY mdio_phy
create_bd_port -dir I -from 94 -to 0 emio_gpio_i
create_bd_port -dir O -from 94 -to 0 emio_gpio_o
create_bd_port -dir O -from 94 -to 0 emio_gpio_t
connect_bd_net [get_bd_ports emio_gpio_i] [get_bd_pins ps8/emio_gpio_i]
connect_bd_net [get_bd_pins ps8/emio_gpio_o] [get_bd_ports emio_gpio_o]
connect_bd_net [get_bd_pins ps8/emio_gpio_t] [get_bd_ports emio_gpio_t]
foreach {pin dir} {sclk_i I sclk_o O m_i I m_o O s_i I ss_i_n I ss_o_n O ss1_o_n O} {
  set p [get_bd_pins -quiet ps8/emio_spi0_$pin]
  if {![llength $p]} { error "PS8 has no emio_spi0_$pin" }
  create_bd_port -dir $dir spi0_$pin
  if {$dir eq "I"} {
    connect_bd_net [get_bd_ports spi0_$pin] $p
  } else {
    connect_bd_net $p [get_bd_ports spi0_$pin]
  }
}
create_bd_port -dir O -type clk pl_clk0
connect_bd_net [get_bd_pins ps8/pl_clk0] [get_bd_ports pl_clk0]
create_bd_port -dir O -type rst pl_aresetn
connect_bd_net [get_bd_pins rst_pl0/peripheral_aresetn] [get_bd_ports pl_aresetn]

foreach p [get_bd_pins -of_objects $g2r] {
  if {[llength [get_bd_nets -quiet -of_objects $p]] == 0 && [get_property DIR $p] eq "O"} { puts "G2R_UNCONNECTED_OUT [get_property NAME $p]" }
  if {[llength [get_bd_nets -quiet -of_objects $p]] == 0 && [get_property DIR $p] eq "I"} { puts "G2R_UNCONNECTED_IN [get_property NAME $p]" }
}
