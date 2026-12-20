// Exercise 3: Mux testbench
// Task: prove all three muxes give the same output.
//
// How to:
//   1. Port-less module. Shared signals sel, a, b, plus one output signal per mux.
//   2. Instantiate mux_assign, mux_if and mux_case, all fed by the same sel, a, b.
//   3. Loop i from 0 to 7, set {sel, a, b} = i, wait #10, $display all three outputs.
//
// Run (from this folder):
//   iverilog -g2012 -o sim 03_mux_assign.v 03_mux_if.v 03_mux_case.v 03_mux_tb.v && vvp sim

