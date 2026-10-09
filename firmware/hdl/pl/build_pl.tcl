# Pascal SDR PL 引脚/功耗验证工程：PS8 + GEM3 RGMII + 全部 PL 引脚 + GTH x4（RX 2×9.8304 / ORx 2×4.9152 / TX 4×4.9152 Gb/s）
# 用法：先 py gen_top.py，再 vivado -mode batch -source build_pl.tcl
set here [file dirname [file normalize [info script]]]
set repo [file normalize $here/../../..]
set root [expr {[info exists ::env(PASCAL_PL_OUT)] ? $::env(PASCAL_PL_OUT) : "D:/pascal-build/pl"}]
file mkdir $root

create_project -force pascal_pl $root/pascal_pl -part xazu4ev-sfvc784-1Q-q
source $repo/firmware/hdl/ps8/ps8_bd.tcl
source $here/bd_pl.tcl
validate_bd_design
save_bd_design
set_property synth_checkpoint_mode None [get_files ps.bd]
generate_target all [get_files ps.bd]
add_files -norecurse [make_wrapper -files [get_files ps.bd] -top]

# 与固件 profile 对齐（firmware/no-OS-pascal）：全部链路走 QPLL0（VCO 9.8304 GHz），PLL 选择 1 = QPLL0
# jphy_rx  = GTH 通道 0/1：RX 9.8304（Rx 帧器 L=2）+ TX 4.9152，SupportLevel 1 自带 GTHE4_COMMON
# jphy_orx = GTH 通道 2/3：RX 4.9152（ORx 帧器 L=2）+ TX 4.9152，SupportLevel 0 借用 jphy_rx 的 QPLL0
foreach {n rxrate loc sl} {jphy_rx 9.8304 X0Y4 1 jphy_orx 4.9152 X0Y6 0} {
  create_ip -name jesd204_phy -vendor xilinx.com -library ip -module_name $n
  set_property -dict [list CONFIG.C_LANES {2} CONFIG.GT_Location $loc CONFIG.SupportLevel $sl \
    CONFIG.C_PLL_SELECTION {1} CONFIG.GT_Line_Rate {4.9152} CONFIG.GT_REFCLK_FREQ {245.76} \
    CONFIG.RX_PLL_SELECTION {1} CONFIG.RX_GT_Line_Rate $rxrate CONFIG.RX_GT_REFCLK_FREQ {245.76} \
    CONFIG.DRPCLK_FREQ {100.0}] [get_ips $n]
  set_property generate_synth_checkpoint false [get_files $n.xci]
  generate_target all [get_ips $n]
}

add_files -norecurse $here/pascal_top.v
add_files -fileset constrs_1 -norecurse [list $repo/hardware/pinout/pascal_pl_pins.xdc $here/pascal_gth_timing.xdc]
set_property top pascal_top [current_fileset]

synth_design -top pascal_top -part xazu4ev-sfvc784-1Q-q
opt_design
place_design
phys_opt_design
route_design

report_utilization -file $root/util.rpt
report_drc -file $root/drc.rpt
report_timing_summary -max_paths 10 -file $root/timing.rpt
report_io -file $root/io.rpt
report_clock_utilization -file $root/clock.rpt
report_ssn -format TXT -file $root/ssn.rpt

set_operating_conditions -ambient_temp 50 -airflow 0 -heatsink none -process typical
report_power -file $root/power_typ_50C.rpt
set_operating_conditions -ambient_temp 50 -airflow 0 -heatsink none -process maximum
report_power -file $root/power_max_50C.rpt
write_checkpoint -force $root/pascal_pl_routed.dcp
puts "BUILD_DONE"
