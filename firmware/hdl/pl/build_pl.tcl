# Pascal SDR PL 引脚/功耗验证工程：PS8 + GEM3 RGMII + 全部 PL 引脚 + GTH x4 @ 9.8304 Gb/s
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

create_ip -name jesd204_phy -vendor xilinx.com -library ip -module_name jphy
set_property -dict [list CONFIG.C_LANES {4} CONFIG.GT_Line_Rate {9.8304} CONFIG.GT_REFCLK_FREQ {245.76} \
  CONFIG.RX_GT_Line_Rate {9.8304} CONFIG.RX_GT_REFCLK_FREQ {245.76} CONFIG.C_PLL_SELECTION {1} CONFIG.RX_PLL_SELECTION {1} \
  CONFIG.Max_Line_Rate {9.8304} CONFIG.Min_Line_Rate {9.8304} CONFIG.DRPCLK_FREQ {100.0}] [get_ips jphy]
set_property generate_synth_checkpoint false [get_files jphy.xci]
generate_target all [get_ips jphy]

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
