# Captures of the finished database; QT_QPA_PLATFORM=offscreen needs no display.
set lib /OpenROAD-flow-scripts/flow/platforms/nangate45
set out $::env(LAB_OUT)
read_liberty $lib/lib/NangateOpenCellLibrary_typical.lib
read_db $out/final.odb
read_sdc $out/final.sdc
source $lib/setRC.tcl
read_spef $out/final.spef
set rect [[ord::get_db_block] getDieArea]
set dbu [[ord::get_db_tech] getDbUnitsPerMicron]
set area {}
foreach side {xMin yMin xMax yMax} {lappend area [expr {double([$rect $side]) / $dbu}]}
gui::fit
gui::set_display_controls "Misc/Instances/Names" visible false
save_image -area $area -width 1400 $out/layout.png
set path [lindex [find_timing_paths -path_delay max -group_path_count 1] 0]
set f [open $out/critical-path-pins.txt w]
foreach point [get_property $path points] {
  set name [get_full_name [get_property $point pin]]
  puts $f $name
  set pin [[ord::get_db_block] findITerm $name]
  if {$pin eq "NULL"} {continue}
  gui::highlight_inst [[$pin getInst] getName] 0
  if {[$pin getNet] ne "NULL"} {gui::highlight_net [[$pin getNet] getName] 0}
}
close $f
save_image -area $area -width 1400 $out/critical-path.png
