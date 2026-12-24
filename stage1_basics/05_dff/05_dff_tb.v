// Exercise 5: D flip-flop (testbench)
// Task: make a clock, apply reset, change d, and watch q follow on clock edges.
//
// How to:
//   1. Port-less module; signals; instantiate dff.
//   2. Start clk at 0, then add `always #5 clk = ~clk;` (a 10-time-unit clock).
//   3. In `initial`: hold rst = 1 for ~2 clocks, then rst = 0, then change d a few times.
//   4. Use $monitor to print time, d and q on every change. End with $finish.
//   5. Optional: add $dumpfile("dff.vcd") and $dumpvars to view waves in GTKWave.
//
// Run (from this folder):
//   iverilog -g2012 -o sim 05_dff.v 05_dff_tb.v && vvp sim

module DFF_tb ();

    reg set, clock = 0, rset;
    wire out;

    DFF DUT (
        .d(set), .clk(clock), .reset(rset),
        .q(out)
    );

    always #5 clock = ~clock;

    initial begin
        rset = 1;
        set = 1;
        #1;
        $monitor("time = %0t | set = %b | reset = %b | output = %b", $time, set, rset, out);
        for (int i = 0; i < 5; i = i+1) begin
            #5;
            set = ~set;
            #5;
        end
        rset = 0;
        for (int i = 0; i < 5; i = i+1) begin
            #5;
            set = ~set;
            #5;
        end
    $finish;
    end

endmodule
