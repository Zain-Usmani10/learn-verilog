// Exercise 5: D flip-flop (design)
// Task: on each rising clock edge, q takes d. A reset sets q to 0.
//
// How to:
//   1. Inputs clk, rst, d; output q.
//   2. Use always_ff @(posedge clk).
//   3. Inside: if rst, q gets 0; else q gets d.
//   4. Use <= (non-blocking) inside always_ff.

module DFF (
    input d, clk, reset,
    output reg q
);

    always_ff @(posedge clk) begin
        if (!reset) q <= d;
        else q <= 1'b0;
    end
    
endmodule