// Exercise 1: Hello wire (testbench)
// Task: set `in` to 0, then 1, and print `out` with $display.
//
// How to:
//   1. Declare a module named hello_wire_tb with NO ports.
//   2. Declare two logic signals to plug into the design (one for in, one for out).
//   3. Instantiate hello_wire and connect its ports to those signals.
//   4. In an `initial` block: set in to 0, wait #10, $display out.
//      Then set in to 1, wait #10, $display out. End with $finish.
//
// Run (from this folder):
//   iverilog -g2012 -o sim 01_hello_wire.v 01_hello_wire_tb.v && vvp sim

module hello_wire_tb ();

    reg in;
    wire out;

    hello_wire DUT (
        .in (in),
        .out (out)
    );

    initial begin
        in = 1'b0;

        $display ("out = %b", out);
        in = 1'b1;
        
        $display ("out = %b", out);
    end

endmodule
