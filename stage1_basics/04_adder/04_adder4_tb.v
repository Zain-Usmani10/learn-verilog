// Exercise 4: 4-bit adder (testbench)
// Task: test 9 + 8 (expect sum = 1, carry = 1, since 17 = 1_0001 in binary).
//
// How to:
//   1. Port-less module; signals with matching widths; instantiate adder4.
//   2. Try 9 + 8 and one case with no carry (e.g. 3 + 4).
//   3. $display with %d for numbers and %b to see the bits.
//
// Run (from this folder):
//   iverilog -g2012 -o sim 04_adder4.v 04_adder4_tb.v && vvp sim

