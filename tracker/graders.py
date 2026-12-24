"""Hidden grading testbenches and broken "mutant" designs.

Each grader is a Verilog testbench that instantiates Zain's module and prints
"GRADER PASS" or "GRADER FAIL: ..." lines.

Each mutant is a deliberately broken version of a module, with the same name
and ports. A good testbench must FAIL when it is run against a mutant.

These live in Python strings (not .v files) so the repo's exercise folders
only ever hold code Zain typed himself.
"""

TIMEOUT = """
  initial begin
    #2000000;
    $display("GRADER FAIL: timeout, the simulation never finished");
    $finish;
  end
"""

# ---------------------------------------------------------------- exercise 6
COUNTER10 = r"""
module grader_top;
  reg clk = 0, rst = 1, en = 0;
  wire [3:0] count;
  counter10 dut (.clk(clk), .rst(rst), .en(en), .count(count));
  always #5 clk = ~clk;

  integer errors = 0, i, model = 0;
  always @(posedge clk) begin
    if (rst)     model <= 0;
    else if (en) model <= (model == 9) ? 0 : model + 1;
  end

  task check;
    begin
      if (count !== model[3:0]) begin
        errors = errors + 1;
        if (errors <= 5)
          $display("GRADER FAIL: t=%0t rst=%b en=%b expected count=%0d, got %0d",
                   $time, rst, en, model, count);
      end
    end
  endtask

  initial begin
    @(negedge clk); @(negedge clk); check;
    rst = 0; en = 1;
    for (i = 0; i < 25; i = i + 1) begin @(negedge clk); check; end
    for (i = 0; i < 60; i = i + 1) begin en = $random; @(negedge clk); check; end
    rst = 1; @(negedge clk); check;
    rst = 0; en = 1;
    for (i = 0; i < 12; i = i + 1) begin @(negedge clk); check; end
    if (errors == 0) $display("GRADER PASS");
    else             $display("GRADER FAIL: %0d mismatches in total", errors);
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

COUNTER10_MUTANT = r"""
module counter10 (input clk, input rst, input en, output reg [3:0] count);
  // BUG: counts 0..10 instead of 0..9
  always @(posedge clk) begin
    if (rst)          count <= 0;
    else if (en)      count <= (count == 10) ? 0 : count + 1;
  end
endmodule
"""

# ---------------------------------------------------------------- exercise 7
def _shift_grader(module, bad):
    model = (
        "m1 <= d; m2 <= d; m3 <= d;" if bad else "m1 <= d; m2 <= m1; m3 <= m2;"
    )
    what = (
        "the collapsed chain: a, b and c should ALL equal d from one clock ago"
        if bad
        else "a = d delayed 1 clock, b = 2 clocks, c = 3 clocks"
    )
    return (
        r"""
module grader_top;
  reg clk = 0, rst = 1, d = 0;
  wire a, b, c;
  MODULE dut (.clk(clk), .rst(rst), .d(d), .a(a), .b(b), .c(c));
  always #5 clk = ~clk;

  reg m1 = 0, m2 = 0, m3 = 0;
  always @(posedge clk) begin
    if (rst) begin m1 <= 0; m2 <= 0; m3 <= 0; end
    else begin MODEL end
  end

  integer errors = 0, i;
  task check;
    begin
      if ({a, b, c} !== {m1, m2, m3}) begin
        errors = errors + 1;
        if (errors <= 5)
          $display("GRADER FAIL: t=%0t expected a,b,c=%b%b%b got %b%b%b (checking WHAT)",
                   $time, m1, m2, m3, a, b, c);
      end
    end
  endtask

  initial begin
    @(negedge clk); @(negedge clk); check;
    rst = 0;
    for (i = 0; i < 80; i = i + 1) begin d = $random; @(negedge clk); check; end
    if (errors == 0) $display("GRADER PASS");
    else             $display("GRADER FAIL: %0d mismatches in total", errors);
    $finish;
  end
""".replace("MODULE", module).replace("MODEL", model).replace("WHAT", what)
        + TIMEOUT
        + "endmodule\n"
    )


SHIFT_GOOD = _shift_grader("shift_good", bad=False)
SHIFT_BAD = _shift_grader("shift_bad", bad=True)

# ---------------------------------------------------------------- exercise 8
BLINK = r"""
module grader_top;
  reg clk = 0, rst = 1;
  wire tick10, led10, tick7, led7;
  blink #(.COUNT(10)) dut10 (.clk(clk), .rst(rst), .tick(tick10), .led(led10));
  blink #(.COUNT(7))  dut7  (.clk(clk), .rst(rst), .tick(tick7),  .led(led7));
  always #5 clk = ~clk;

  integer errors = 0, cyc = 0;
  integer last_t10 = -1, last_l10 = -1, last_t7 = -1, last_l7 = -1;
  integer n_t10 = 0, n_l10 = 0, n_t7 = 0, n_l7 = 0;
  reg pl10 = 0, pl7 = 0;

  task bad(input integer got, input integer want, input [8*24-1:0] what);
    begin
      errors = errors + 1;
      if (errors <= 6)
        $display("GRADER FAIL: %0s came %0d clocks apart, expected %0d", what, got, want);
    end
  endtask

  always @(negedge clk) if (!rst) begin
    cyc = cyc + 1;
    if (tick10) begin
      if (last_t10 >= 0 && cyc - last_t10 != 10) bad(cyc - last_t10, 10, "tick (COUNT=10)");
      last_t10 = cyc; n_t10 = n_t10 + 1;
    end
    if (tick7) begin
      if (last_t7 >= 0 && cyc - last_t7 != 7) bad(cyc - last_t7, 7, "tick (COUNT=7)");
      last_t7 = cyc; n_t7 = n_t7 + 1;
    end
    if (led10 !== pl10) begin
      if (last_l10 >= 0 && cyc - last_l10 != 10) bad(cyc - last_l10, 10, "led toggles (COUNT=10)");
      last_l10 = cyc; n_l10 = n_l10 + 1;
    end
    if (led7 !== pl7) begin
      if (last_l7 >= 0 && cyc - last_l7 != 7) bad(cyc - last_l7, 7, "led toggles (COUNT=7)");
      last_l7 = cyc; n_l7 = n_l7 + 1;
    end
    pl10 = led10; pl7 = led7;
  end

  initial begin
    repeat (3) @(negedge clk);
    if (led10 !== 1'b0 || led7 !== 1'b0) begin
      errors = errors + 1;
      $display("GRADER FAIL: led should be 0 while rst is high (got %b)", led10);
    end
    rst = 0;
    repeat (90) @(negedge clk);
    if (n_t10 < 6 || n_t7 < 8) begin
      errors = errors + 1;
      $display("GRADER FAIL: saw only %0d ticks with COUNT=10 in 90 clocks. Is COUNT a parameter that your counter really uses?", n_t10);
    end
    if (n_l10 < 6 || n_l7 < 8) begin
      errors = errors + 1;
      $display("GRADER FAIL: led toggled only %0d times with COUNT=10 in 90 clocks", n_l10);
    end
    if (errors == 0) $display("GRADER PASS");
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

# ---------------------------------------------------------------- exercise 9
TRAFFIC = r"""
module grader_top;
  reg clk = 0, rst = 1, tick = 0;
  wire [1:0] l1, l2;
  traffic #(.G_TICKS(5), .Y_TICKS(2), .R_TICKS(4)) dut1 (.clk(clk), .rst(rst), .tick(tick), .light(l1));
  traffic #(.G_TICKS(3), .Y_TICKS(1), .R_TICKS(2)) dut2 (.clk(clk), .rst(rst), .tick(tick), .light(l2));
  always #5 clk = ~clk;

  integer errors = 0, k;
  integer s1 = 0, c1 = 0, s2 = 0, c2 = 0;   // model state (0 G, 1 Y, 2 R) and ticks seen in it

  function integer len1(input integer s); len1 = (s == 0) ? 5 : (s == 1) ? 2 : 4; endfunction
  function integer len2(input integer s); len2 = (s == 0) ? 3 : (s == 1) ? 1 : 2; endfunction

  task check;
    begin
      if (l1 !== s1[1:0]) begin
        errors = errors + 1;
        if (errors <= 6) $display("GRADER FAIL: before tick %0d (G=5,Y=2,R=4): expected light=%0d, got %0d", k, s1, l1);
      end
      if (l2 !== s2[1:0]) begin
        errors = errors + 1;
        if (errors <= 6) $display("GRADER FAIL: before tick %0d (G=3,Y=1,R=2): expected light=%0d, got %0d", k, s2, l2);
      end
    end
  endtask

  initial begin
    repeat (3) @(negedge clk);
    rst = 0;
    for (k = 0; k < 26; k = k + 1) begin
      repeat (3) @(negedge clk);
      check;
      tick = 1; @(negedge clk); tick = 0;
      c1 = c1 + 1; if (c1 == len1(s1)) begin s1 = (s1 + 1) % 3; c1 = 0; end
      c2 = c2 + 1; if (c2 == len2(s2)) begin s2 = (s2 + 1) % 3; c2 = 0; end
    end
    repeat (3) @(negedge clk); check;
    if (errors == 0) $display("GRADER PASS");
    else             $display("GRADER FAIL: %0d mismatches in total (0=GREEN 1=YELLOW 2=RED)", errors);
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

TRAFFIC_MUTANT = r"""
module traffic #(parameter integer G_TICKS = 5, Y_TICKS = 2, R_TICKS = 4)
                (input clk, input rst, input tick, output reg [1:0] light);
  // BUG: yellow is held one tick too long
  reg [31:0] n;
  always @(posedge clk) begin
    if (rst) begin light <= 0; n <= 0; end
    else if (tick) begin
      if ((light == 0 && n == G_TICKS - 1) || (light == 1 && n == Y_TICKS) ||
          (light == 2 && n == R_TICKS - 1)) begin
        light <= (light == 2) ? 2'd0 : light + 2'd1;
        n <= 0;
      end else n <= n + 1;
    end
  end
endmodule
"""

# --------------------------------------------------------------- exercise 10
SPI_TX = r"""
module grader_top;
  reg clk = 0, rst = 1, start = 0;
  reg [7:0] data = 0;
  wire sclk, mosi, cs_n, done;
  spi_tx #(.CLK_DIV(4)) dut (.clk(clk), .rst(rst), .start(start), .data(data),
                             .sclk(sclk), .mosi(mosi), .cs_n(cs_n), .done(done));
  always #5 clk = ~clk;

  integer errors = 0, nbits = 0, t, k;
  reg [7:0] rx = 0;
  reg mosi_s = 0, done_prev = 0;

  // A real receiver sees mosi as it was just BEFORE sclk rises.
  always @(negedge clk) mosi_s <= mosi;
  always @(posedge sclk) if (!cs_n) begin rx = {rx[6:0], mosi_s}; nbits = nbits + 1; end

  always @(negedge clk) if (!rst) begin
    if (done && done_prev) begin
      errors = errors + 1;
      if (errors <= 6) $display("GRADER FAIL: t=%0t done stayed high for more than one clock", $time);
    end
    if (cs_n && sclk) begin
      errors = errors + 1;
      if (errors <= 6) $display("GRADER FAIL: t=%0t sclk is high while cs_n is high (mode 0: sclk idles low)", $time);
    end
    done_prev = done;
  end

  task send(input [7:0] b);
    begin
      rx = 0; nbits = 0;
      @(negedge clk); data = b; start = 1;
      @(negedge clk); start = 0; data = ~b;   // data changes: your module must have latched it
      t = 0;
      while (!done && t < 2000) begin @(negedge clk); t = t + 1; end
      if (t >= 2000) begin
        errors = errors + 1;
        $display("GRADER FAIL: done never pulsed after start (byte %h)", b);
      end else begin
        if (nbits != 8) begin
          errors = errors + 1;
          $display("GRADER FAIL: byte %h: saw %0d sclk rising edges with cs_n low, expected 8", b, nbits);
        end else if (rx !== b) begin
          errors = errors + 1;
          $display("GRADER FAIL: sent %h but the receiver got %h (MSB first, sampled on sclk rising)", b, rx);
        end
      end
      repeat (3) @(negedge clk);
      if (cs_n !== 1'b1) begin
        errors = errors + 1;
        $display("GRADER FAIL: cs_n is not high again 3 clocks after done (byte %h)", b);
      end
      repeat (4) @(negedge clk);
    end
  endtask

  initial begin
    repeat (3) @(negedge clk);
    if (cs_n !== 1'b1 || sclk !== 1'b0) begin
      errors = errors + 1;
      $display("GRADER FAIL: while idle, cs_n must be 1 and sclk 0 (got cs_n=%b sclk=%b)", cs_n, sclk);
    end
    rst = 0;
    repeat (2) @(negedge clk);
    send(8'hA5); send(8'h3C); send(8'h00); send(8'hFF); send(8'h81);
    for (k = 0; k < 4; k = k + 1) send($random);
    if (errors == 0) $display("GRADER PASS");
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

# --------------------------------------------------------------- exercise 11
SKID_REG = r"""
module grader_top;
  localparam N = 300;
  reg clk = 0, rst = 1;
  reg  [7:0] in_data = 0;
  reg        in_valid = 0, out_ready = 0;
  wire       in_ready, out_valid;
  wire [7:0] out_data;
  skid_reg #(.W(8)) dut (.clk(clk), .rst(rst), .in_data(in_data), .in_valid(in_valid), .in_ready(in_ready),
                         .out_data(out_data), .out_valid(out_valid), .out_ready(out_ready));
  always #5 clk = ~clk;

  reg [7:0] mem [0:N-1];
  reg [7:0] expq [0:N+9];
  integer idx = 0, wr = 0, rd = 0, errors = 0, i, transfers = 0;
  reg acc = 0, held = 0, phase_tp = 0;
  reg [7:0] held_data = 0;

  always @(posedge clk) if (!rst) begin
    // stability rule: data must not change while it is waiting
    if (held) begin
      if (!out_valid || out_data !== held_data) begin
        errors = errors + 1;
        if (errors <= 6) $display("GRADER FAIL: t=%0t out_valid/out_data changed while out_ready was low", $time);
      end
    end
    held = out_valid && !out_ready;
    held_data = out_data;
    if (in_valid && in_ready) begin
      expq[wr] = in_data; wr = wr + 1; idx = idx + 1; acc = 1;
    end
    if (out_valid && out_ready) begin
      transfers = transfers + 1;
      if (rd >= wr) begin
        errors = errors + 1;
        if (errors <= 6) $display("GRADER FAIL: t=%0t a word came out that was never sent (duplicate?)", $time);
      end else if (out_data !== expq[rd]) begin
        errors = errors + 1;
        if (errors <= 6) $display("GRADER FAIL: t=%0t word %0d: expected %h, got %h (dropped or reordered data)", $time, rd, expq[rd], out_data);
      end
      rd = rd + 1;
    end
  end

  // sender: once valid is up it stays up, with the same data, until accepted
  always @(negedge clk) if (!rst && !phase_tp) begin
    if (!in_valid || acc) begin
      acc = 0;
      if (idx < N && ($random & 7) < 5) begin in_valid = 1; in_data = mem[idx]; end
      else in_valid = 0;
    end
    out_ready = (($random & 7) < 5);
  end

  initial begin
    for (i = 0; i < N; i = i + 1) mem[i] = $random;
    repeat (3) @(negedge clk);
    rst = 0;
    while (idx < N - 60) @(negedge clk);
    // throughput: both sides always willing
    phase_tp = 1; in_valid = 1; in_data = mem[idx]; out_ready = 1; acc = 0;
    transfers = 0;
    for (i = 0; i < 50; i = i + 1) begin
      @(negedge clk);
      if (acc) begin acc = 0; if (idx < N) in_data = mem[idx]; else in_valid = 0; end
    end
    if (transfers < 45) begin
      errors = errors + 1;
      $display("GRADER FAIL: with in_valid=1 and out_ready=1 for 50 clocks, only %0d words moved. A full-speed register should move one per clock.", transfers);
    end
    in_valid = 0;
    repeat (10) @(negedge clk);
    if (rd != wr) begin
      errors = errors + 1;
      $display("GRADER FAIL: %0d words went in but %0d came out", wr, rd);
    end
    if (errors == 0) $display("GRADER PASS");
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

SKID_REG_MUTANT = r"""
module skid_reg #(parameter integer W = 8) (
  input clk, input rst,
  input [W-1:0] in_data, input in_valid, output in_ready,
  output reg [W-1:0] out_data, output reg out_valid, input out_ready);
  // BUG: always ready, so a waiting word is overwritten (dropped)
  assign in_ready = 1'b1;
  always @(posedge clk) begin
    if (rst) out_valid <= 0;
    else if (in_valid) begin out_data <= in_data; out_valid <= 1; end
    else if (out_ready) out_valid <= 0;
  end
endmodule
"""

# --------------------------------------------------------------- exercise 12
def _mac_grader(module, latency):
    return (
        r"""
module grader_top;
  reg clk = 0;
  reg  [7:0] a = 0, b = 0, c = 0;
  wire [16:0] y;
  MODULE #(.W(8)) dut (.clk(clk), .a(a), .b(b), .c(c), .y(y));
  always #5 clk = ~clk;

  reg [16:0] hist [0:255];
  integer k, errors = 0;
  initial begin
    for (k = 0; k < 200; k = k + 1) begin
      @(negedge clk);
      if (k >= LAT + 1 && y !== hist[k - LAT]) begin
        errors = errors + 1;
        if (errors <= 5) $display("GRADER FAIL: expected y=%0d (inputs from LAT clock(s) earlier), got %0d", hist[k - LAT], y);
      end
      a = $random; b = $random; c = $random;
      hist[k] = a * b + c;
    end
    if (errors == 0) $display("GRADER PASS");
    else $display("GRADER FAIL: %0d wrong results. y must be a*b+c, exactly LAT clock(s) after the inputs.", errors);
    $finish;
  end
""".replace("MODULE", module).replace("LAT", str(latency))
        + TIMEOUT
        + "endmodule\n"
    )


MAC_1STAGE = _mac_grader("mac_1stage", 1)
MAC_2STAGE = _mac_grader("mac_2stage", 2)

# --------------------------------------------------------------- exercise 13
FIFO8 = r"""
module grader_top;
  reg clk = 0, rst = 1, wr_en = 0, rd_en = 0;
  reg  [7:0] wr_data = 0;
  wire [7:0] rd_data;
  wire full, empty;
  fifo8 #(.W(8), .DEPTH(8)) dut (.clk(clk), .rst(rst), .wr_en(wr_en), .wr_data(wr_data),
                                 .rd_en(rd_en), .rd_data(rd_data), .full(full), .empty(empty));
  always #5 clk = ~clk;

  reg [7:0] q [0:7];
  integer head = 0, cnt = 0, errors = 0, i;
  reg did_read = 0;
  reg [7:0] exp_rd = 0;

  // model: what the FIFO should do at each clock edge
  reg do_rd, do_wr;
  always @(posedge clk) begin
    did_read = 0;
    if (rst) begin head = 0; cnt = 0; end
    else begin
      do_rd = rd_en && cnt > 0;    // decided from the state BEFORE this edge
      do_wr = wr_en && cnt < 8;
      if (do_rd) begin exp_rd = q[head]; head = (head + 1) % 8; did_read = 1; end
      if (do_wr) q[(head + cnt - do_rd) % 8] = wr_data;
      cnt = cnt + do_wr - do_rd;
    end
  end

  task check(input [8*40-1:0] where);
    begin
      if (empty !== (cnt == 0) || full !== (cnt == 8)) begin
        errors = errors + 1;
        if (errors <= 6) $display("GRADER FAIL: %0s: holding %0d words, expected full=%b empty=%b, got full=%b empty=%b",
                                  where, cnt, (cnt == 8), (cnt == 0), full, empty);
      end
      if (did_read && rd_data !== exp_rd) begin
        errors = errors + 1;
        if (errors <= 6) $display("GRADER FAIL: %0s: read returned %h, expected %h (first in, first out)", where, rd_data, exp_rd);
      end
    end
  endtask

  initial begin
    repeat (3) @(negedge clk);
    rst = 0; @(negedge clk); check("after reset");
    for (i = 0; i < 8; i = i + 1) begin wr_en = 1; wr_data = 8'h10 + i; @(negedge clk); check("filling"); end
    wr_en = 1; wr_data = 8'hEE; @(negedge clk); check("write while full (must be ignored)");
    wr_en = 0;
    for (i = 0; i < 8; i = i + 1) begin rd_en = 1; @(negedge clk); check("draining"); end
    rd_en = 1; @(negedge clk); check("read while empty (must be ignored)");
    rd_en = 0; @(negedge clk);
    for (i = 0; i < 600; i = i + 1) begin
      wr_en = !full  && (($random & 3) != 0);
      rd_en = !empty && (($random & 3) == 0 || ($random & 1));
      wr_data = $random;
      @(negedge clk); check("random traffic");
    end
    if (errors == 0) $display("GRADER PASS");
    else $display("GRADER FAIL: %0d problems in total", errors);
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

FIFO8_MUTANT = r"""
module fifo8 #(parameter integer W = 8, parameter integer DEPTH = 8) (
  input clk, input rst, input wr_en, input [W-1:0] wr_data,
  input rd_en, output reg [W-1:0] rd_data, output full, output empty);
  // BUG: full comes one word too late, so the 9th write overwrites the oldest word
  reg [W-1:0] mem [0:DEPTH-1];
  reg [2:0] wp, rp;
  reg [4:0] count;
  assign full  = (count == DEPTH + 1);
  assign empty = (count == 0);
  always @(posedge clk) begin
    if (rst) begin wp <= 0; rp <= 0; count <= 0; end
    else begin
      if (wr_en && !full) begin mem[wp] <= wr_data; wp <= wp + 1; end
      if (rd_en && !empty) begin rd_data <= mem[rp]; rp <= rp + 1; end
      count <= count + (wr_en && !full) - (rd_en && !empty);
    end
  end
endmodule
"""

# --------------------------------------------------------------- exercise 14
SYNC2 = r"""
`timescale 1ns/1ps
module grader_top;
  reg clk = 0, rst = 1, d = 0;
  wire q;
  sync2 dut (.clk(clk), .rst(rst), .d(d), .q(q));
  always #15 clk = ~clk;   // 33 MHz destination clock

  integer errors = 0, k;
  reg old;
  initial begin
    repeat (3) @(posedge clk);
    #1 rst = 0;
    repeat (3) @(posedge clk);
    for (k = 0; k < 8; k = k + 1) begin
      #5 old = d; d = ~d;                // change d well away from a clock edge
      @(posedge clk); #1;
      if (q !== old) begin
        errors = errors + 1;
        $display("GRADER FAIL: q changed after only 1 destination edge. A 2-flop synchroniser takes 2.");
      end
      @(posedge clk); #1;
      if (q !== d) begin
        errors = errors + 1;
        $display("GRADER FAIL: q (%b) does not equal d (%b) after 2 destination edges", q, d);
      end
      repeat (2) @(posedge clk);
    end
    if (errors == 0) $display("GRADER PASS");
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

PULSE_SYNC = r"""
`timescale 1ns/1ps
module grader_top;
  reg src_clk = 0, dst_clk = 0, src_rst = 1, dst_rst = 1, pulse_in = 0;
  wire pulse_out;
  pulse_sync dut (.src_clk(src_clk), .src_rst(src_rst), .pulse_in(pulse_in),
                  .dst_clk(dst_clk), .dst_rst(dst_rst), .pulse_out(pulse_out));
  always #5 src_clk = ~src_clk;                    // 100 MHz source
  initial begin #3; forever #15 dst_clk = ~dst_clk; end   // 33 MHz destination

  integer n_in = 0, n_out = 0, errors = 0, k, gap;
  reg prev = 0;
  always @(posedge dst_clk) begin
    if (!dst_rst && pulse_out) begin
      n_out = n_out + 1;
      if (prev) begin
        errors = errors + 1;
        if (errors <= 5) $display("GRADER FAIL: pulse_out stayed high for more than one destination clock");
      end
    end
    prev = pulse_out;
  end

  initial begin
    #100; @(negedge src_clk) src_rst = 0;
    @(negedge dst_clk) dst_rst = 0;
    repeat (5) @(negedge dst_clk);
    for (k = 0; k < 20; k = k + 1) begin
      gap = 30 + ($random & 31);
      repeat (gap) @(negedge src_clk);
      if (n_out != n_in) begin
        errors = errors + 1;
        if (errors <= 5) $display("GRADER FAIL: %0d pulses sent but %0d arrived before the next one", n_in, n_out);
        n_out = n_in;
      end
      pulse_in = 1; @(negedge src_clk); pulse_in = 0;    // exactly one 10 ns source pulse
      n_in = n_in + 1;
    end
    repeat (10) @(negedge dst_clk);
    if (n_out != n_in) begin
      errors = errors + 1;
      $display("GRADER FAIL: %0d pulses sent, %0d arrived", n_in, n_out);
    end
    if (errors == 0) $display("GRADER PASS");
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

# ------------------------------------------------------------------- registry
# key -> (grader source, list of design files it needs, relative to the repo)
S2 = "stage2_sequential"
S3 = "stage3_interfaces_timing"

FILES = {
    "counter10": f"{S2}/06_counter/06_counter10.v",
    "shift_good": f"{S2}/07_shift_reg/07_shift_good.v",
    "shift_bad": f"{S2}/07_shift_reg/07_shift_bad.v",
    "blink": f"{S2}/08_blink/08_blink.v",
    "traffic": f"{S2}/09_traffic_fsm/09_traffic.v",
    "spi_tx": f"{S3}/10_spi_tx/10_spi_tx.v",
    "skid_reg": f"{S3}/11_handshake/11_skid_reg.v",
    "mac_1stage": f"{S3}/12_pipeline/12_mac_1stage.v",
    "mac_2stage": f"{S3}/12_pipeline/12_mac_2stage.v",
    "fifo8": f"{S3}/13_fifo/13_fifo8.v",
    "sync2": f"{S3}/14_cdc/14_sync2.v",
    "pulse_sync": f"{S3}/14_cdc/14_pulse_sync.v",
}

GRADERS = {
    "counter10": COUNTER10,
    "shift_good": SHIFT_GOOD,
    "shift_bad": SHIFT_BAD,
    "blink": BLINK,
    "traffic": TRAFFIC,
    "spi_tx": SPI_TX,
    "skid_reg": SKID_REG,
    "mac_1stage": MAC_1STAGE,
    "mac_2stage": MAC_2STAGE,
    "fifo8": FIFO8,
    "sync2": SYNC2,
    "pulse_sync": PULSE_SYNC,
}

MUTANTS = {
    "counter10": COUNTER10_MUTANT,
    "traffic": TRAFFIC_MUTANT,
    "skid_reg": SKID_REG_MUTANT,
    "fifo8": FIFO8_MUTANT,
}

# Zain's own testbenches, and which design files each one needs.
TESTBENCHES = {
    "tb06": (f"{S2}/06_counter/06_counter10_tb.v", ["counter10"]),
    "tb07": (f"{S2}/07_shift_reg/07_shift_tb.v", ["shift_good", "shift_bad"]),
    "tb08": (f"{S2}/08_blink/08_blink_tb.v", ["blink"]),
    "tb09": (f"{S2}/09_traffic_fsm/09_traffic_tb.v", ["traffic"]),
    "tb10": (f"{S3}/10_spi_tx/10_spi_tx_tb.v", ["spi_tx"]),
    "tb11": (f"{S3}/11_handshake/11_skid_reg_tb.v", ["skid_reg"]),
    "tb13": (f"{S3}/13_fifo/13_fifo8_tb.v", ["fifo8"]),
}


# ------------------------------------------------------ design mastery: UART TX
UART_TX = r"""
module grader_top;
  reg clk = 0, rst = 1, start = 0;
  reg [7:0] data = 0;
  wire tx, busy, done;
  uart_tx #(.CLKS_PER_BIT(8)) dut (.clk(clk), .rst(rst), .start(start), .data(data), .tx(tx), .busy(busy), .done(done));
  always #5 clk = ~clk;

  integer errors = 0, k, t, b, ndone;
  reg [7:0] got;
  reg done_prev = 0;
  always @(negedge clk) if (!rst) begin
    if (done && done_prev) begin errors = errors + 1; if (errors <= 6) $display("GRADER FAIL: done stayed high for more than one clock"); end
    done_prev = done;
  end

  task send(input [7:0] v);
    begin
      @(negedge clk); data = v; start = 1;
      @(negedge clk); start = 0; data = ~v;          // your module must have latched it
      t = 0; while (tx === 1'b1 && t < 50) begin @(negedge clk); t = t + 1; end
      if (t >= 50) begin errors = errors + 1; $display("GRADER FAIL: no start bit appeared after start (byte %h)", v); end
      else begin
        if (!busy) begin errors = errors + 1; $display("GRADER FAIL: busy should be high while sending"); end
        repeat (3) @(negedge clk);                       // middle of the start bit
        if (tx !== 1'b0) begin errors = errors + 1; $display("GRADER FAIL: start bit is not 0 for a whole bit time"); end
        for (b = 0; b < 8; b = b + 1) begin repeat (8) @(negedge clk); got[b] = tx; end
        repeat (8) @(negedge clk);
        if (tx !== 1'b1) begin errors = errors + 1; $display("GRADER FAIL: stop bit is not 1 (byte %h)", v); end
        if (got !== v) begin errors = errors + 1; $display("GRADER FAIL: sent %h, a receiver sampling mid-bit got %h (LSB first, 8 clocks per bit)", v, got); end
        ndone = 0; t = 0;
        while (t < 12) begin if (done) ndone = ndone + 1; @(negedge clk); t = t + 1; end
        if (ndone != 1) begin errors = errors + 1; $display("GRADER FAIL: done should pulse once at the end of the stop bit (saw %0d)", ndone); end
        if (busy) begin errors = errors + 1; $display("GRADER FAIL: busy still high after the byte finished"); end
      end
      repeat (3) @(negedge clk);
    end
  endtask

  initial begin
    repeat (3) @(negedge clk);
    if (tx !== 1'b1) begin errors = errors + 1; $display("GRADER FAIL: tx must idle high"); end
    rst = 0; repeat (3) @(negedge clk);
    send(8'hA5); send(8'h00); send(8'hFF); send(8'h3C);
    for (k = 0; k < 4; k = k + 1) send($random);
    if (errors == 0) $display("GRADER PASS");
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

# ------------------------------------------------------ design mastery: UART RX
UART_RX = r"""
`timescale 1ns/1ps
module grader_top;
  reg clk = 0, rst = 1, rx = 1;
  wire [7:0] data;
  wire valid, frame_error;
  uart_rx #(.CLKS_PER_BIT(8)) dut (.clk(clk), .rst(rst), .rx(rx), .data(data), .valid(valid), .frame_error(frame_error));
  always #5 clk = ~clk;                     // 10 ns clock, so one bit = 80 ns

  integer errors = 0, nvalid = 0, nferr = 0, k, i;
  reg [7:0] last = 0;
  always @(posedge clk) if (!rst) begin
    if (valid) begin nvalid = nvalid + 1; last = data; end
    if (frame_error) nferr = nferr + 1;
  end

  task frame(input [7:0] v, input stop);
    begin
      rx = 0; #80;
      for (i = 0; i < 8; i = i + 1) begin rx = v[i]; #80; end
      rx = stop; #80;
      rx = 1; #240;
    end
  endtask

  task expect_byte(input [7:0] v);
    begin
      nvalid = 0; nferr = 0;
      frame(v, 1);
      if (nvalid != 1) begin errors = errors + 1; $display("GRADER FAIL: byte %h: valid pulsed %0d times, expected once", v, nvalid); end
      else if (last !== v) begin errors = errors + 1; $display("GRADER FAIL: sent %h, received %h (8N1, LSB first)", v, last); end
      if (nferr != 0) begin errors = errors + 1; $display("GRADER FAIL: byte %h: frame_error pulsed on a good frame", v); end
    end
  endtask

  initial begin
    #33; rst = 0; #203;                   // rx changes at times that don't line up with clk
    expect_byte(8'h55); expect_byte(8'hA5); expect_byte(8'h00); expect_byte(8'hFF);
    for (k = 0; k < 4; k = k + 1) expect_byte($random);
    // a short glitch (under half a bit) must not produce a byte
    nvalid = 0; nferr = 0; rx = 0; #20; rx = 1; #800;
    if (nvalid != 0 || nferr != 0) begin errors = errors + 1; $display("GRADER FAIL: a 20 ns glitch was taken as a start bit"); end
    // a bad stop bit must give frame_error and no valid
    nvalid = 0; nferr = 0; frame(8'h3C, 0); #400;
    if (nferr != 1 || nvalid != 0) begin errors = errors + 1; $display("GRADER FAIL: bad stop bit: expected one frame_error and no valid, got %0d frame_error, %0d valid", nferr, nvalid); end
    expect_byte(8'hC3);
    if (errors == 0) $display("GRADER PASS");
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

# ------------------------------------------------------ design mastery: CRC-16
CRC16 = r"""
module grader_top;
  reg  [15:0] crc_in;
  reg  [7:0]  data;
  wire [15:0] crc_out;
  crc16 dut (.crc_in(crc_in), .data(data), .crc_out(crc_out));

  function [15:0] model(input [15:0] c0, input [7:0] d);
    integer i; reg [15:0] c;
    begin
      c = c0 ^ {d, 8'h00};
      for (i = 0; i < 8; i = i + 1) c = c[15] ? ({c[14:0], 1'b0} ^ 16'h1021) : {c[14:0], 1'b0};
      model = c;
    end
  endfunction

  reg [8*9-1:0] s = "123456789";
  reg [15:0] acc;
  integer i, errors = 0;
  initial begin
    acc = 16'hFFFF;
    for (i = 8; i >= 0; i = i - 1) begin
      crc_in = acc; data = s[i*8 +: 8]; #1; acc = crc_out;
    end
    if (acc !== 16'h29B1) begin errors = errors + 1; $display("GRADER FAIL: \"123456789\" from 0xFFFF gave %h, CRC-16/CCITT-FALSE should give 29b1", acc); end
    for (i = 0; i < 300; i = i + 1) begin
      crc_in = $random; data = $random; #1;
      if (crc_out !== model(crc_in, data)) begin
        errors = errors + 1;
        if (errors <= 5) $display("GRADER FAIL: crc_in=%h data=%h: expected %h, got %h", crc_in, data, model(crc_in, data), crc_out);
      end
    end
    if (errors == 0) $display("GRADER PASS");
    $finish;
  end
endmodule
"""

# ------------------------------------------------------ design mastery: pipeline with valid
MAC_PIPE = r"""
module grader_top;
  reg clk = 0, rst = 1, in_valid = 0;
  reg  [7:0] a = 0, b = 0, c = 0;
  wire out_valid;
  wire [16:0] y;
  mac_pipe #(.W(8)) dut (.clk(clk), .rst(rst), .in_valid(in_valid), .a(a), .b(b), .c(c), .out_valid(out_valid), .y(y));
  always #5 clk = ~clk;

  reg [16:0] hy [0:511];
  reg        hv [0:511];
  integer k, errors = 0;
  initial begin
    for (k = 0; k < 512; k = k + 1) hv[k] = 0;
    repeat (3) @(negedge clk);
    if (out_valid !== 1'b0) begin errors = errors + 1; $display("GRADER FAIL: out_valid must be 0 while rst is high"); end
    rst = 0;
    for (k = 0; k < 300; k = k + 1) begin
      @(negedge clk);
      if (k >= 2) begin
        if (out_valid !== hv[k - 2]) begin
          errors = errors + 1;
          if (errors <= 5) $display("GRADER FAIL: clock %0d: out_valid=%b but in_valid was %b two clocks earlier", k, out_valid, hv[k - 2]);
        end else if (out_valid && y !== hy[k - 2]) begin
          errors = errors + 1;
          if (errors <= 5) $display("GRADER FAIL: clock %0d: y=%0d, expected %0d (a*b+c from two clocks earlier)", k, y, hy[k - 2]);
        end
      end
      in_valid = $random; a = $random; b = $random; c = $random;
      hv[k] = in_valid; hy[k] = a * b + c;
    end
    if (errors == 0) $display("GRADER PASS");
    $finish;
  end
""" + TIMEOUT + "endmodule\n"

S1D = "stage4_design_mastery"
FILES.update({
    "uart_tx": f"{S1D}/16_uart/16_uart_tx.v",
    "uart_rx": f"{S1D}/16_uart/16_uart_rx.v",
    "crc16": f"{S1D}/17_crc_pipeline/17_crc16.v",
    "mac_pipe": f"{S1D}/17_crc_pipeline/17_mac_pipe.v",
})
GRADERS.update({"uart_tx": UART_TX, "uart_rx": UART_RX, "crc16": CRC16, "mac_pipe": MAC_PIPE})
