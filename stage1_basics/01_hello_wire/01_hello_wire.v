// Exercise 1: Hello wire (design)
// Task: make a module where out = in.
//
// How to:
//   1. Declare a module named hello_wire with one input `in` and one output `out` (type: logic).
//   2. Connect them with a single `assign` statement.
//   3. Close with endmodule.

module hello_wire (
    input in,
    output out
);

assign out = in;

endmodule