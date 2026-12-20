// Exercise 2: Logic gates (testbench)
// Task: loop through all 4 combos of a, b and print a truth table.
//
// How to:
//   1. Port-less module, signals for every port, instantiate the design.
//   2. In an `initial` block, write a for loop with an int i from 0 to 3.
//   3. Inside the loop: set {a, b} = i  (the low 2 bits of i fill a and b), wait #10, $display one row.
//   4. Print a header line before the loop. End with $finish.
//
// Run (from this folder):
//   iverilog -g2012 -o sim 02_gates.v 02_gates_tb.v && vvp sim

module gates_tb ();

    reg a,b;
    wire g1,g2,g3,g4;

    gates DUT (
        .a(a),
        .b(b),
        .and_out(g1),
        .or_out(g2),
        .xor_out(g3),
        .not_a(g4)
    );

    initial begin
        a = 0;
        b = 0;
        #10;
        $display ("a \t| b \t| and_out \t| or_out \t| xor_out \t| not_a");
        for (int i = {a,b}; i<4; i = i+1) begin
            b = i[0];
            a = i[1];
            #10;
            $display ("%b \t| %b \t| %b \t\t| %b \t\t| %b \t\t| %b", i[1], i[0], g1,g2,g3,g4);
        end

    $finish;
    end
endmodule