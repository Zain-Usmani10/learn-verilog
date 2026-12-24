// Exercise 16b: UART receiver (design)
//
// module uart_rx #(parameter integer CLKS_PER_BIT = 434)
//               (input clk, input rst, input rx, output [7:0] data, output valid, output frame_error);
// - rx is asynchronous: synchronise it first
// - find the start bit, check it again half a bit later (ignore short glitches), sample each bit in its middle
// - good stop bit: valid pulses for 1 clock with the byte on data
// - bad stop bit: frame_error pulses instead, and no valid
// - rst: synchronous, active high. The tracker tests CLKS_PER_BIT = 8
// - yes, this is your Interstellar receiver. Write it from memory.
// File: stage4_design_mastery/16_uart/16_uart_rx.v

