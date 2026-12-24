// Exercise 16a: UART transmitter (design)
//
// module uart_tx #(parameter integer CLKS_PER_BIT = 434)
//               (input clk, input rst, input start, input [7:0] data, output tx, output busy, output done);
// - 8N1: start bit 0, 8 data bits LSB first, stop bit 1; each bit lasts CLKS_PER_BIT clocks
// - tx idles high; start is a 1-clock pulse, latch data on it
// - busy is high while a byte is going out; done pulses for 1 clock at the end of the stop bit
// - rst: synchronous, active high. The tracker tests CLKS_PER_BIT = 8
// File: stage4_design_mastery/16_uart/16_uart_tx.v

