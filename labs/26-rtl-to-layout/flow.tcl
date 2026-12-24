# Mapped netlist to finished, extracted layout. Nangate45, one corner.
set lib /OpenROAD-flow-scripts/flow/platforms/nangate45
set out $::env(LAB_OUT)

# 1. The library: technology and cell outlines (LEF), delays and power (Liberty).
read_lef $lib/lef/NangateOpenCellLibrary.tech.lef
read_lef $lib/lef/NangateOpenCellLibrary.macro.mod.lef
read_liberty $lib/lib/NangateOpenCellLibrary_typical.lib
read_verilog $out/mapped.v
link_design accumulator
read_sdc $::env(LAB_SDC)
source $lib/setRC.tcl

proc checkpoint {stage} {
  global out
  tee -file $out/$stage-setup.rpt {report_checks -path_delay max -fields {slew cap fanout input_pins} -format full_clock_expanded -digits 4}
  tee -file $out/$stage-hold.rpt {report_checks -path_delay min -fields {slew cap fanout input_pins} -format full_clock_expanded -digits 4}
  tee -file $out/$stage-limits.rpt {report_check_types -max_slew -max_capacitance -max_fanout -violators}
  tee -file $out/$stage-area.rpt {report_design_area}
  set f [open $out/$stage-timing.json w]
  puts $f "{\"setup_ns\": [sta::worst_slack -max], \"hold_ns\": [sta::worst_slack -min]}"
  close $f
  write_db $out/$stage.odb
  write_sdc $out/$stage.sdc
}

# Connect every power pin by name. Repeated after each step that adds cells.
add_global_connection -net VDD -inst_pattern .* -pin_pattern ^VDD$ -power
add_global_connection -net VSS -inst_pattern .* -pin_pattern ^VSS$ -ground

# 2. Floorplan: core size, pins and power grid.
initialize_floorplan -utilization 55 -aspect_ratio 1 -core_space 3 \
  -site FreePDK45_38x28_10R_NP_162NW_34O
source $lib/make_tracks.tcl
place_pins -hor_layers metal5 -ver_layers metal6
global_connect
source /OpenROAD-flow-scripts/flow/designs/nangate45/gcd/grid_strategy-M1-M4-M7.tcl
pdngen

# 3. Placement, then stronger or extra cells where a net is overloaded.
set_routing_layers -signal metal2-metal6 -clock metal4-metal6
set_global_routing_layer_adjustment metal2-metal6 0.3
global_placement -density 0.65
estimate_parasitics -placement
repair_design -slew_margin 20 -cap_margin 20
detailed_placement
check_placement -verbose
estimate_parasitics -placement
checkpoint placed

# 4. Clock tree. From here the clock has a real arrival time at each register.
clock_tree_synthesis -root_buf CLKBUF_X3 -buf_list {CLKBUF_X1 CLKBUF_X2 CLKBUF_X3} -sink_clustering_enable
repair_clock_nets
detailed_placement
set_propagated_clock [all_clocks]
estimate_parasitics -placement
tee -file $out/cts-tree.rpt {report_cts}
checkpoint cts

# 5. Timing repair: setup first, then delay on paths that arrive too early.
repair_timing -setup
repair_timing -hold -hold_margin 0.03 -max_buffer_percent 50
detailed_placement
check_placement -verbose
estimate_parasitics -placement
checkpoint repaired

# 6. Routing, then body ties and filler in every free site.
global_connect
global_route -guide_file $out/route.guide -congestion_iterations 100
detailed_route -output_drc $out/route-drc.rpt
filler_placement {TAPCELL_X1 FILLCELL_X1}
global_connect
check_placement -verbose

# 7. Extraction: timing from the wires that were actually drawn.
extract_parasitics -ext_model_file $lib/rcx_patterns.rules
write_spef $out/final.spef
read_spef $out/final.spef
checkpoint final
tee -file $out/final-constraints.rpt {check_setup -verbose}
tee -file $out/final-min-period.rpt {report_clock_min_period -include_port_paths}
tee -file $out/final-skew.rpt {report_clock_skew}

# 8. Views for the checks that follow.
write_def $out/final.def
write_verilog -remove_cells {TAPCELL_X1 FILLCELL_X1} $out/final.v
write_cdl -masters $lib/cdl/NangateOpenCellLibrary.cdl $out/final.cdl

set block [ord::get_db_block]
set dbu [[ord::get_db_tech] getDbUnitsPerMicron]
proc um2 {rect} {global dbu; return [expr {double([$rect dx]) * [$rect dy] / $dbu / $dbu}]}
set open 0; set cells 0; set physical 0; set area 0.0
set csv [open $out/final-cells.csv w]
puts $csv "instance,cell,x_um,y_um,width_um,height_um"
foreach i [$block getInsts] {
  set m [$i getMaster]
  if {[$m getName] in {TAPCELL_X1 FILLCELL_X1}} {incr physical} else {
    incr cells
    set area [expr {$area + double([$m getWidth]) * [$m getHeight] / $dbu / $dbu}]
  }
  set box [$i getBBox]
  puts $csv "[$i getName],[$m getName],[expr {double([$box xMin])/$dbu}],[expr {double([$box yMin])/$dbu}],[expr {double([$box getDX])/$dbu}],[expr {double([$box getDY])/$dbu}]"
  foreach t [$i getITerms] {
    if {[$t getSigType] in {POWER GROUND} && [$t getNet] eq "NULL"} {incr open}
  }
}
close $csv
set f [open $out/final-layout.json w]
puts $f "{\"cells\": $cells, \"physical_only_cells\": $physical, \"cell_area_um2\": $area, \"core_area_um2\": [um2 [$block getCoreArea]], \"die_area_um2\": [um2 [$block getDieArea]], \"open_power_pins\": $open}"
close $f
