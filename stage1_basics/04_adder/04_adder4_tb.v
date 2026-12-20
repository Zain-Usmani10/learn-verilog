// Exercise 4: 4-bit adder (testbench)
// Task: test 9 + 8 (expect sum = 1, carry = 1, since 17 = 1_0001 in binary).
//
// How to:
//   1. Port-less module; signals with matching widths; instantiate adder4.
//   2. Try 9 + 8 and one case with no carry (e.g. 3 + 4).
//   3. $display with %d for numbers and %b to see the bits.
//
// Run (from this folder):
//   iverilog -g2012 -o sim 04_adder4.v 04_adder4_tb.v && vvp sim

module adder4_tb ();

    reg [3:0] a, b;
    wire [3:0] sum;
    wire carry;

    adder_4bit DUT (
        .a(a), .b(b),
        .sum(sum), .carry(carry)
    );

    initial begin
        // Test 1: general
        a = 4'b0000;
        b = 4'b0000;
        $display("\ti_dec \t| a_binary \t| a_dec \t| b_binary \t| b_dec \t| rst_binary \t| rst_dec");
        for (int i = {a,b}; i < 2**8; i = i + 1) begin
            a = i >> 4;
            b = i;
            #10;
            $display("%d \t| %b \t\t| %d \t\t| %b \t\t| %d \t\t| %b \t| %d", i,a,a,b,b,{carry,sum},{carry,sum});
        end

        // Test 2: 4 + 3
        a = 4;
        b = 3;
        #10
        $display ("4 + 3 = %d", {carry, sum});

        // Test 2: 9+8
        a = 9;
        b = 8;
        #10
        $display ("9 + 8 = %d", {carry, sum});

    $finish;
    end
endmodule