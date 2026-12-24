// Exercise 6: Count to 10 (design)
// Task: a counter that goes 0, 1, 2 ... 9, then back to 0 on every clock.
// Add an `en` input that pauses the counter when low.

module counter (
    input wire clk, enable
    output reg [3:0] count = 1'b0000;
);

    always @(posedge clk) begin
        if (enable == 1 && count < 10) begin
            count = count + 1;
        end
    end

endmodule