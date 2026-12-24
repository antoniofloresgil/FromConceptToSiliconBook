# The same layout and clock, with two sources of switching activity.
set lib /OpenROAD-flow-scripts/flow/platforms/nangate45
set out $::env(LAB_OUT)
read_liberty $lib/lib/NangateOpenCellLibrary_typical.lib
read_db $out/final.odb
read_sdc $out/final.sdc
source $lib/setRC.tcl
read_spef $out/final.spef
set_power_activity -global -activity 0.1
tee -file $out/power-assumed.rpt {report_power}
unset_power_activity -global
# Verilator adds TOP above the test. A wrong scope annotates nothing and
# still prints a plausible total, so run.py checks the annotation count.
read_vcd -scope TOP/tb_accumulator/dut $out/gates/activity.vcd
tee -file $out/power-simulated.rpt {report_power}
tee -file $out/power-annotation.rpt {report_activity_annotation}
