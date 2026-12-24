// Exercise 17a: CRC-16 step (design)
//
// module crc16 (input [15:0] crc_in, input [7:0] data, output [15:0] crc_out);
// - one byte step of CRC-16/CCITT-FALSE: polynomial 0x1021, MSB first, pure combinational logic
// - starting from 0xFFFF, the bytes "123456789" must give 0x29B1
// - also from your Interstellar project. Write it from memory.
// File: stage4_design_mastery/17_crc_pipeline/17_crc16.v

