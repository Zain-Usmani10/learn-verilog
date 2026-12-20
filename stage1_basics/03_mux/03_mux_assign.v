// Exercise 3a: 2-to-1 mux with assign
// Task: y = b when sel is 1, otherwise y = a.
//
// How to:
//   1. Module mux_assign: inputs sel, a, b; output y.
//   2. One `assign` using the ternary operator ?: (same as C++).

module MUX_assign (
    input a,b,sel,
    output y
);

assign y = (sel) ? b : a;

endmodule

// Tertiary: assign y = (sel) ? b : a;
// Also this would work too?:
    // if (sel) y <= a;
    // else if (!sel) y <= b;
