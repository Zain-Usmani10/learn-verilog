// Exercise 3b: 2-to-1 mux with always_comb + if/else
// Task: same mux, different style.
//
// How to:
//   1. Module mux_if: same ports as mux_assign.
//   2. Inside always_comb, use if/else to pick b or a.
//   3. Use = (not <=) inside always_comb.
//   4. Always include the else. Without it you get a latch (we'll see why).

module MUX_if (
    input sel, a, b,
    output reg y
);

always @(*) begin
    if (sel) y = b;
    else y = a;
end

endmodule