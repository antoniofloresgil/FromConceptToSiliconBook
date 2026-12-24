# One clock. The default request is 1 ns, or 1 GHz.
create_clock -name core_clk -period $::env(LAB_PERIOD) [get_ports Clk]
set_clock_uncertainty 0.02 [get_clocks core_clk]
# What the outside world does around the block.
set inputs [get_ports {Reset Enable Clear A* B*}]
set outputs [get_ports {Sum* Valid Overflow}]
set_input_delay -max 0.10 -clock core_clk $inputs
set_input_delay -min 0.02 -clock core_clk $inputs
set_output_delay -max 0.10 -clock core_clk $outputs
set_output_delay -min 0.02 -clock core_clk $outputs
set_input_transition 0.02 $inputs
# This Liberty uses fF, so five means a 5 fF output load.
set_load 5.0 $outputs
