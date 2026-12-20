// Exercise 3c: 2-to-1 mux with always_comb + case
// Task: same mux, third style.
//
// How to:
//   1. Module mux_case: same ports.
//   2. Inside always_comb, write case (sel) with one branch for 0 and one for 1.
//   3. Add a `default` branch. Close with endcase.

module MUX_case (
    input wire sel, a, b,
    output reg y
);

always @(*) begin
    case (sel)
        1'b1: y = b;
        1'b0: y = a;
        default: y = 1'bx;
    endcase
end

endmodule