// Exercise 17b: pipelined MAC with valid (design)
//
// module mac_pipe #(parameter integer W = 8)
//                (input clk, input rst, input in_valid, input [W-1:0] a, b, c,
//                 output out_valid, output [2*W:0] y);
// - y = a*b + c over 2 pipeline stages (like mac_2stage)
// - out_valid is in_valid delayed by exactly the same 2 clocks, so it lines up with y
// - rst: synchronous, active high, clears the valid pipeline
// File: stage4_design_mastery/17_crc_pipeline/17_mac_pipe.v

