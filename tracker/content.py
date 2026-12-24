"""The locked plan: one entry per day, each with the gates that must pass.

Gate types
  module   : the tracker simulates your design against a hidden grader
  tb       : your own testbench must pass on your design (and fail on a broken one)
  quiz     : multiple choice or number answers, all must be right
  gauntlet : timed bug hunt, a minimum score
  record   : an audio recording of you explaining, with a minimum length and a checklist
  written  : short written answers with a minimum length
  report   : numbers from your Quartus timing reports
  mock     : reflection after a mock interview with Claude
  summary  : the project summary for Bhumi
  file     : a file in the repo that must exist and be long enough
"""

INTERVIEW = "2027-01-06T10:00:00-05:00"
STUDY_END = "2027-01-02"

# ------------------------------------------------------------------ specs
SPEC = {
    "counter10": """module counter10 (input clk, input rst, input en, output [3:0] count);
- rst: synchronous, active high: count becomes 0
- en = 1: count goes up by 1 on every rising edge: 0, 1, ... 9, 0, 1, ...
- en = 0: count holds its value
File: stage2_sequential/06_counter/06_counter10.v""",
    "shift_good": """module shift_good (input clk, input rst, input d, output a, output b, output c);
- on every rising edge: a takes d, b takes a, c takes b (written with <=)
- rst: synchronous, active high: a, b and c become 0
File: stage2_sequential/07_shift_reg/07_shift_good.v""",
    "shift_bad": """module shift_bad (input clk, input rst, input d, output a, output b, output c);
- the same three lines as shift_good, in the same order, but written with =
- this test PASSES only if the chain really collapses: a, b and c all equal d from one clock ago
File: stage2_sequential/07_shift_reg/07_shift_bad.v""",
    "blink": """module blink #(parameter integer COUNT = 25_000_000) (input clk, input rst, output tick, output led);
- tick: high for exactly 1 clock out of every COUNT clocks (a clock enable, not a new clock)
- led: toggles once every COUNT clocks (use tick to toggle it)
- rst: synchronous, active high: led = 0
- the tracker tests COUNT = 10 and COUNT = 7, so COUNT must really be used
File: stage2_sequential/08_blink/08_blink.v""",
    "traffic": """module traffic #(parameter integer G_TICKS = 5, Y_TICKS = 2, R_TICKS = 4)
               (input clk, input rst, input tick, output [1:0] light);
- light encoding: GREEN = 0, YELLOW = 1, RED = 2 (use a typedef enum inside)
- order: GREEN -> YELLOW -> RED -> GREEN ...
- each colour lasts that many tick pulses: the light changes on the Nth tick it sees in that colour
- rst: synchronous, active high: light = GREEN
- tick is a 1-clock pulse; only count ticks, never use tick as a clock
File: stage2_sequential/09_traffic_fsm/09_traffic.v""",
    "spi_tx": """module spi_tx #(parameter integer CLK_DIV = 4)
              (input clk, input rst, input start, input [7:0] data,
               output sclk, output mosi, output cs_n, output done);
- SPI mode 0: sclk idles low; the receiver samples mosi on sclk RISING edges
- start is a 1-clock pulse with data valid on that clock; latch data (it may change right after)
- cs_n goes low for the whole byte, 8 bits MSB first, exactly 8 sclk rising edges
- CLK_DIV = clk cycles per sclk half-period
- done: a 1-clock pulse after the last bit; cs_n back high by 3 clocks after done
- while idle: cs_n = 1, sclk = 0. rst: synchronous, active high
File: stage3_interfaces_timing/10_spi_tx/10_spi_tx.v""",
    "skid_reg": """module skid_reg #(parameter integer W = 8) (input clk, input rst,
    input [W-1:0] in_data, input in_valid, output in_ready,
    output [W-1:0] out_data, output out_valid, input out_ready);
- a one-word register between a sender (in_*) and a receiver (out_*)
- a word moves on a clock edge where valid && ready on that side
- never drop, duplicate or reorder a word
- while out_valid && !out_ready, out_valid and out_data must not change
- full speed: with in_valid = 1 and out_ready = 1, one word per clock
- rst: synchronous, active high: out_valid = 0
File: stage3_interfaces_timing/11_handshake/11_skid_reg.v""",
    "mac_1stage": """module mac_1stage #(parameter integer W = 8) (input clk, input [W-1:0] a, b, c, output [2*W:0] y);
- y = a*b + c, unsigned, ready exactly 1 clock after the inputs (one register, on y)
File: stage3_interfaces_timing/12_pipeline/12_mac_1stage.v""",
    "mac_2stage": """module mac_2stage #(parameter integer W = 8) (input clk, input [W-1:0] a, b, c, output [2*W:0] y);
- the same maths split over 2 clocks: register a*b (and c) in the middle, then add
- y ready exactly 2 clocks after the inputs
File: stage3_interfaces_timing/12_pipeline/12_mac_2stage.v""",
    "fifo8": """module fifo8 #(parameter integer W = 8, parameter integer DEPTH = 8)
             (input clk, input rst, input wr_en, input [W-1:0] wr_data,
              input rd_en, output [W-1:0] rd_data, output full, output empty);
- first in, first out, 8 words
- write happens when wr_en && !full; writes while full are ignored
- read happens when rd_en && !empty: rd_data updates ON that clock edge (registered read)
- reads while empty are ignored
- full = holding 8 words, empty = holding 0 words, both correct every clock
- rst: synchronous, active high: empty
File: stage3_interfaces_timing/13_fifo/13_fifo8.v""",
    "sync2": """module sync2 (input clk, input rst, input d, output q);
- exactly 2 flip-flops in a row on clk: q equals d after the 2nd clk edge
- rst: synchronous, active high
File: stage3_interfaces_timing/14_cdc/14_sync2.v""",
    "pulse_sync": """module pulse_sync (input src_clk, input src_rst, input pulse_in,
                   input dst_clk, input dst_rst, output pulse_out);
- pulse_in: a 1-cycle pulse on src_clk (100 MHz in the test)
- pulse_out: exactly ONE 1-cycle pulse on dst_clk (33 MHz) for each pulse_in
- pulses are at least 10 destination clocks apart
- hint: a plain 2-flop synchroniser on pulse_in will miss pulses. Why?
File: stage3_interfaces_timing/14_cdc/14_pulse_sync.v""",
    "uart_tx": """module uart_tx #(parameter integer CLKS_PER_BIT = 434)
              (input clk, input rst, input start, input [7:0] data, output tx, output busy, output done);
- 8N1: start bit 0, 8 data bits LSB first, stop bit 1; each bit lasts CLKS_PER_BIT clocks
- tx idles high; start is a 1-clock pulse, latch data on it
- busy is high while a byte is going out; done pulses for 1 clock at the end of the stop bit
- rst: synchronous, active high. The tracker tests CLKS_PER_BIT = 8
File: stage4_design_mastery/16_uart/16_uart_tx.v""",
    "uart_rx": """module uart_rx #(parameter integer CLKS_PER_BIT = 434)
              (input clk, input rst, input rx, output [7:0] data, output valid, output frame_error);
- rx is asynchronous: synchronise it first
- find the start bit, check it again half a bit later (ignore short glitches), sample each bit in its middle
- good stop bit: valid pulses for 1 clock with the byte on data
- bad stop bit: frame_error pulses instead, and no valid
- rst: synchronous, active high. The tracker tests CLKS_PER_BIT = 8
- yes, this is your Interstellar receiver. Write it from memory.
File: stage4_design_mastery/16_uart/16_uart_rx.v""",
    "crc16": """module crc16 (input [15:0] crc_in, input [7:0] data, output [15:0] crc_out);
- one byte step of CRC-16/CCITT-FALSE: polynomial 0x1021, MSB first, pure combinational logic
- starting from 0xFFFF, the bytes "123456789" must give 0x29B1
- also from your Interstellar project. Write it from memory.
File: stage4_design_mastery/17_crc_pipeline/17_crc16.v""",
    "mac_pipe": """module mac_pipe #(parameter integer W = 8)
               (input clk, input rst, input in_valid, input [W-1:0] a, b, c,
                output out_valid, output [2*W:0] y);
- y = a*b + c over 2 pipeline stages (like mac_2stage)
- out_valid is in_valid delayed by exactly the same 2 clocks, so it lines up with y
- rst: synchronous, active high, clears the valid pipeline
File: stage4_design_mastery/17_crc_pipeline/17_mac_pipe.v""",
}

TB_RULES = """Your testbench must check itself:
- print PASS at the end only if every check passed
- print a line containing FAIL (or use $error) on any mismatch
- always end with $finish"""


def module_gate(gid, title, keys):
    return {"id": gid, "type": "module", "title": title, "keys": keys,
            "spec": "\n\n".join(SPEC[k] for k in keys)}


def tb_gate(gid, title, tb, mutant):
    note = TB_RULES
    if mutant:
        note += ("\n\nThe tracker will also swap in a broken version of the design. "
                 "Your testbench must FAIL on it, or the gate stays locked.")
    return {"id": gid, "type": "tb", "title": title, "tb": tb, "mutant": mutant, "spec": note}


def mc(q, options, answer, why, code=None):
    return {"kind": "mc", "q": q, "options": options, "answer": answer, "why": why, "code": code}


def num(q, answer, tol, unit, why):
    return {"kind": "num", "q": q, "answer": answer, "tol": tol, "unit": unit, "why": why}


# ------------------------------------------------------------------ quizzes
Q_DAY1 = [
    mc("After one clock edge, what does c hold?",
       ["The old value of b", "The old value of a", "x", "Its own old value"], 1,
       "With =, b takes a immediately, then c reads the NEW b, which is the old a. The chain collapses.",
       code="always @(posedge clk) begin\n  b = a;\n  c = b;\nend"),
    mc("A synchronous reset takes effect...",
       ["The moment rst goes high", "Only on a clock edge while rst is high",
        "Only when the clock stops", "On the falling edge of rst"], 1,
       "Synchronous means it is just another input sampled at the clock edge."),
    mc("When en = 0, what does the counter's register load on each edge?",
       ["0", "Its own current value (it holds)", "x", "count + 1"], 1,
       "An enable is a mux in front of the flop (or its CE pin): the flop reloads its own value."),
    mc("Your counter should go 0..9. Which compare is correct?",
       ["if (count == 10) count <= 0;", "if (count == 9) count <= 0;",
        "if (count < 10) count <= 0;", "if (count > 9) count <= count + 1;"], 1,
       "When count is 9, the next value must be 0. Comparing with 10 lets it reach 10: an off-by-one."),
    mc("In SystemVerilog, what can logic replace?",
       ["Only reg", "Only wire", "Both reg and wire, except a net with several drivers",
        "Nothing, it is for testbenches"], 2,
       "logic works for anything with a single driver, whether assign or always drives it."),
]

Q_DAY2 = [
    mc("A Moore FSM's outputs depend on...", ["State only", "State and inputs", "Inputs only", "The clock edge count"], 0,
       "Moore: state only, so outputs change only on a clock edge. Mealy: state and inputs."),
    mc("What does this create?", ["A flip-flop", "A latch on next", "A 2-to-1 mux", "Nothing, it is a syntax error"], 1,
       "When state is not GREEN or YELLOW, next is not assigned, so it must hold: a latch. Add a default or set next = state first.",
       code="always_comb begin\n  case (state)\n    GREEN:  next = YELLOW;\n    YELLOW: next = RED;\n  endcase\nend"),
    mc("Why use a tick (clock enable) instead of a divided clock?",
       ["Divided clocks use less power", "A divided clock creates a new clock domain on general routing, with skew and timing problems",
        "Ticks are faster", "The synthesiser cannot build counters"], 1,
       "Everything stays on one global clock, so timing analysis and CDC stay simple."),
    num("A tick every 25,000,000 clocks from a counter that starts at 0: what value does the counter compare against?",
        24999999, 0, "", "0 to N-1 is N clocks, so compare with 25,000,000 - 1."),
    num("How many bits does that counter need?", 25, 0, "bits", "2^24 = 16.8 million is too small, 2^25 = 33.5 million fits."),
]

Q_DAY3 = [
    mc("SPI mode 0 means...", ["sclk idles low, data sampled on the rising edge", "sclk idles high, sampled on the rising edge",
                               "sclk idles low, sampled on the falling edge", "cs_n is active high"], 0,
       "Mode 0: CPOL = 0 (idle low), CPHA = 0 (sample on the first, rising, edge)."),
    mc("Sending 0xA5 MSB first, what is the first bit on mosi?", ["0", "1"], 1, "0xA5 = 1010_0101, so the MSB is 1."),
    mc("In a valid/ready interface, when does a word move?",
       ["When valid rises", "When ready rises", "On a clock edge where valid and ready are both 1", "Whenever data changes"], 2,
       "Both sides agree on the same edge. That is the whole rule."),
    mc("Once the sender raises valid, it must...",
       ["Drop it after one clock", "Keep valid high and data stable until ready is seen", "Wait for ready before raising valid", "Toggle it every clock"], 1,
       "Otherwise the receiver could miss or get a changed word. And valid must never wait for ready, or both sides can deadlock."),
    mc("For a one-word register at full speed, in_ready should be...",
       ["out_ready", "!out_valid", "!out_valid || out_ready", "1"], 2,
       "Ready if empty, or if the word inside leaves on this same edge. Just !out_valid works but runs at half speed."),
]

Q_DAY4 = [
    mc("Why wait (#10 or a clock edge) between setting inputs and checking outputs?",
       ["To save simulation time", "Checking in the same instant is a race: outputs may not have updated yet",
        "Verilog requires it", "To let the clock warm up"], 1, "Set, wait, check. Same-time reads depend on the simulator's ordering."),
    mc("The difference between $display and $monitor?",
       ["None", "$display prints once when called; $monitor prints whenever its signals change",
        "$monitor only works with clocks", "$display only prints binary"], 1, "$monitor is set up once and fires on every change."),
    mc("count is x. What does (count != 5) give, and does an if (count != 5) fire?",
       ["1, fires", "x, does not fire", "0, does not fire", "Compile error"], 1,
       "Comparisons with x give x, and if (x) is false. Use !== in checks, which gives 1 here."),
    mc("A self-checking testbench...", ["Prints values for you to read", "Compares outputs to expected values and reports pass or fail itself",
                                        "Needs GTKWave", "Only works in SystemVerilog"], 1,
       "It must never depend on you reading output by eye."),
    mc("Why drive inputs on the falling edge (or a little after the rising edge)?",
       ["It looks nicer in waves", "So flops never sample an input in the same instant it changes",
        "Inputs must change on falling edges in hardware", "It halves the simulation time"], 1,
       "Changing inputs exactly at the rising edge is another race."),
]

Q_DAY5 = [
    mc("An 8-deep FIFO with 3-bit pointers: how do you tell full from empty when the pointers are equal?",
       ["You cannot", "Keep a count, or give each pointer one extra bit", "Use a 2-bit pointer", "Check rd_data"], 1,
       "Equal pointers mean empty or full. A count or an extra wrap bit tells them apart."),
    mc("A write while the FIFO is full should...", ["Overwrite the oldest word", "Be ignored (and maybe flagged as overflow)",
                                                    "Reset the FIFO", "Increase the depth"], 1, "Losing data silently is the worst outcome."),
    mc("Pointers crossing between clock domains in an async FIFO are sent as...", ["Binary", "Gray code", "One-hot", "BCD"], 1,
       "Gray code changes one bit per step, so a synchroniser can never catch a half-changed value."),
    mc("Registered read means rd_data...", ["Changes the moment rd_en rises", "Updates on the clock edge where the read happens",
                                            "Is always the next word", "Needs a separate clock"], 1, "It is a flop output, valid after the edge."),
]

Q_DAY6 = [
    mc("Find the bug.", ["Missing begin/end", "Latch: y is not assigned when en = 0", "Should be always_ff", "a must be a reg"], 1,
       "Combinational logic must assign every output on every path. Add else y = 0 (or a default).",
       code="always_comb\n  if (en) y = a;"),
    mc("Find the bug.", ["Nothing", "count is driven by two always blocks", "Missing reset", "Should use ="], 1,
       "One signal, one always block. Merge the logic.",
       code="always_ff @(posedge clk) if (rst) count <= 0;\nalways_ff @(posedge clk) if (en)  count <= count + 1;"),
    mc("a and b are 8 bits. Find the bug.", ["Nothing", "The carry is lost: sum needs 9 bits", "Use - instead of +", "Use assign"], 1,
       "8 + 8 bits needs 9 bits. Declare logic [8:0] sum.",
       code="logic [7:0] sum;\nassign sum = a + b;"),
    mc("x is signed, y is unsigned. Find the bug.", ["Nothing", "The multiply is unsigned because one operand is unsigned",
                                                     "p is too wide", "* is not synthesisable"], 1,
       "If any operand is unsigned, Verilog does unsigned maths. Use $signed(y), or declare y signed.",
       code="logic signed [7:0] x;\nlogic        [7:0] y;\nlogic signed [15:0] p;\nassign p = x * y;"),
    mc("The data takes 2 clocks to compute. Find the bug.", ["Nothing", "valid comes out 1 clock before its data", "data_d2 is too narrow", "Missing reset on data"], 1,
       "valid must be delayed by the same number of stages as the data.",
       code="always_ff @(posedge clk) begin\n  data_d1 <= f(data_in);\n  data_d2 <= g(data_d1);\n  valid_d <= valid_in;\nend"),
    mc("btn comes straight from a push button pin. Find the bug.", ["Nothing", "No synchroniser: btn can go metastable inside the FSM",
                                                                    "Should use =", "state is too wide"], 1,
       "An asynchronous input needs 2 flops (and usually debouncing) before logic uses it.",
       code="always_ff @(posedge clk)\n  if (btn) state <= RUN;"),
    mc("What does this assertion do?", ["Nothing in simulation", "Reports an error whenever full and empty are both 1",
                                        "Forces full to 0", "Resets the FIFO"], 1,
       "Immediate assertions check a condition when the line runs; concurrent ones (assert property) check over clocks.",
       code="always_ff @(posedge clk)\n  assert (!(full && empty)) else $error(\"full and empty at once\");"),
]

Q_DAY7 = [
    num("100 MHz clock. Tco = 0.5 ns, logic + routing = 7.2 ns, Tsu = 0.3 ns, no skew. Setup slack?", 2.0, 0.01, "ns",
        "Required = 10 - 0.3 = 9.7. Arrival = 0.5 + 7.2 = 7.7. Slack = 9.7 - 7.7 = 2.0 ns."),
    num("The same path at 125 MHz. Setup slack?", 0.0, 0.01, "ns", "Period 8 ns: 8 - 0.3 - 7.7 = 0.0 ns. It just meets."),
    num("Fmax of that path?", 125, 0.5, "MHz", "Fmax = 1 / (0.5 + 7.2 + 0.3) ns = 1 / 8 ns = 125 MHz."),
    num("50 MHz clock and WNS = +1.51 ns. Fmax?", 54.08, 0.1, "MHz", "1 / (20 - 1.51) ns = 1 / 18.49 ns = 54.08 MHz. These are your Interstellar numbers."),
    num("Period 5 ns, capture clock arrives 0.4 ns LATER than launch. Tco 0.3, data 4.6, Tsu 0.2. Setup slack?", 0.3, 0.01, "ns",
        "Required = 5 + 0.4 - 0.2 = 5.2. Arrival = 0.3 + 4.6 = 4.9. Slack = 0.3 ns. Late capture helps setup."),
    num("Same skew (capture 0.4 ns late). Tco 0.3, data 0.1, Th 0.2. Hold slack?", -0.2, 0.01, "ns",
        "Hold slack = arrival - (skew + Th) = 0.4 - (0.4 + 0.2) = -0.2 ns. Late capture hurts hold."),
    num("Back to the 100 MHz path (slack 2.0 ns), now with 0.15 ns clock uncertainty. Setup slack?", 1.85, 0.01, "ns",
        "Uncertainty is subtracted from the required time: 2.0 - 0.15 = 1.85 ns."),
    num("A path: Tco 0.5, logic 9.0, Tsu 0.3. You split the logic into two equal halves with a register. New Fmax?", 188.68, 0.6, "MHz",
        "Each stage: 0.5 + 4.5 + 0.3 = 5.3 ns, so 188.7 MHz (was 1 / 9.8 ns = 102 MHz). One extra clock of latency."),
    mc("Why can't you fix a hold violation by slowing the clock?",
       ["You can", "Hold compares launch and capture on the SAME edge, so the period is not in the equation",
        "Slower clocks have more skew", "Hold only exists at high temperature"], 1, "Setup depends on the period; hold does not."),
    mc("Hold problems are usually worst at the...", ["Slow corner (hot, low voltage)", "Fast corner (cold, high voltage)", "Typical corner", "Same at every corner"], 1,
       "Fast silicon makes data arrive too early. Setup is worst at the slow corner."),
    mc("TNS means...", ["Total negative slack: the sum of all negative slacks", "Typical node speed", "Timing not satisfied count", "The worst single slack"], 0,
       "WNS is the worst single slack; TNS adds up every failing endpoint."),
]

Q_DAY8 = [
    mc("The difference between a false path and a multicycle path?",
       ["None", "A false path is never analysed; a multicycle path is analysed with more clock cycles allowed",
        "A multicycle path is never analysed", "False paths only apply to inputs"], 1,
       "Multicycle: the data really is used, just N clocks later. Remember the matching hold adjustment."),
    mc("set_clock_groups -asynchronous between clk_a and clk_b...",
       ["Makes them synchronous", "Tells the tools not to time paths between them, so you must handle CDC yourself",
        "Adds a synchroniser", "Locks them to the same PLL"], 1, "Wrong to use when the clocks are related and the paths really need timing."),
    mc("set_input_delay models...", ["Delay inside the FPGA", "When data arrives at the pin, relative to the clock, from the device outside",
                                     "A delay you add to slow the input", "Clock skew"], 1, "It tells the tools how much of the period is already used outside."),
    mc("A reset that fans out to 10,000 flops fails timing. A good fix?",
       ["Remove the reset", "Register and duplicate the reset (a reset tree), or reset only what needs it",
        "Lower the voltage", "Make it a latch"], 1, "High fanout means long routing. Duplicated drivers each drive fewer loads."),
    mc("The best first fix for a long arithmetic path that fails setup?",
       ["Change the seed", "Pipeline it (add a register), keeping valid in step", "Add a false path", "Run the clock faster"], 1,
       "Tool settings help a little; restructuring the logic helps a lot."),
    mc("A multiply fails timing at 200 MHz. What hardware detail helps most?",
       ["Using LUTs instead", "Using the DSP block's own input and output registers", "Wider wires", "An async reset"], 1,
       "DSP blocks are fast only when their internal pipeline registers are used."),
]

Q_DAY9 = [
    mc("Metastability is...", ["A timing report error", "A flop output stuck between 0 and 1 for a while after its setup or hold is violated",
                               "A bug in the synthesiser", "Glitching in combinational logic"], 1, "It settles, but not in a bounded time."),
    mc("Two flops in a row...", ["Remove metastability completely", "Make it very unlikely to reach the logic (MTBF goes up enormously)",
                                 "Are only for buses", "Add a clock of latency and nothing else"], 1, "The first flop gets a whole clock to settle."),
    mc("A 1-clock pulse at 100 MHz into a 33 MHz domain through a 2-flop synchroniser...", ["Always arrives", "Can be missed completely",
                                                                                          "Arrives twice", "Is fine if you add a third flop"], 1,
       "The pulse is shorter than the slow clock period. Convert it to a toggle, sync the toggle, then detect its edges."),
    mc("A 16-bit counter value must cross clock domains. Best option?", ["16 separate 2-flop synchronisers",
                                                                       "Gray-code it (it counts by 1), or use a handshake or an async FIFO",
                                                                       "Send it twice", "Use set_false_path and nothing else"], 1,
       "Separate synchronisers can catch some bits old and some new: a value that never existed."),
    mc("Why assert reset asynchronously but release it synchronously?", ["It saves flops",
                                                                       "Reset works with no clock, and every flop leaves reset on the same edge (no recovery/removal problems)",
                                                                       "It is faster", "It removes metastability everywhere"], 1,
       "Your Interstellar reset_sync does exactly this."),
    mc("Which SDC tells the tools that two clocks are unrelated?", ["set_multicycle_path", "set_clock_groups -asynchronous",
                                                                   "create_generated_clock", "derive_clock_uncertainty"], 1,
       "Then set_max_delay (or the vendor's synchroniser constraints) for the crossing paths you do care about."),
]

Q_DAY10 = [
    num("uart_rx: what is CLKS_PER_BIT?", 434, 0, "", "50,000,000 / 115,200 = 434.03, rounded to 434. Baud error about 0.006%."),
    mc("Why does rx_sync reset to 2'b11?", ["No reason", "The UART line idles high, so 0 would look like a start bit",
                                            "It saves a flop", "Quartus requires it"], 1, "A low level means a start bit."),
    mc("What is S_WAIT_HIGH for?", ["Parity", "After a bad stop bit, wait for the line to go idle so a stuck-low line is not read as endless start bits",
                                    "Baud detection", "Waiting for the CRC"], 1, "It stops a broken line from flooding the frame receiver."),
    mc("voter.v: a == c but b differs. What is voted?", ["b", "a", "All zeros", "No majority"], 1, "voted = (ab | ac) ? a : b, and ac is true."),
    mc("Why vote on the whole tuple instead of bit by bit?", ["It is smaller", "Bitwise voting can build a value none of the copies ever held",
                                                             "Quartus cannot vote bits", "It is faster"], 1, "This is your own comment in voter.v."),
    mc("What do (* preserve, dont_merge *) stop?", ["Timing analysis", "Quartus merging the three identical lane registers into one",
                                                   "Reset", "Clock gating"], 1, "Identical registers look redundant to synthesis."),
    mc("Which of these IS triplicated?", ["The plan", "The tick counter", "The voter", "The fuel ledger"], 3,
       "The control tuple (state, mask, fuel, burn ticks) is triplicated. The plan, tick counter, voter and supervisor are single points of failure."),
    mc("What happens to the mission when link_watchdog sets link_lost?", ["The burn is cancelled", "Nothing: it only drives the displays",
                                                                         "The board resets", "It goes to SAFE"], 1, "The spacecraft flies the stored plan regardless."),
    mc("How is UART_RX constrained in interstellar.sdc?", ["set_input_delay", "set_false_path, because it is asynchronous and synchronised inside",
                                                           "set_multicycle_path", "It is not mentioned"], 1, "Be ready to defend this choice."),
    mc("CRC-16/CCITT-FALSE uses...", ["Polynomial 0x8005, init 0x0000", "Polynomial 0x1021, init 0xFFFF",
                                      "Polynomial 0x1021, init 0x0000", "Polynomial 0x04C11DB7"], 1, "Check value for \"123456789\" is 0x29B1."),
]

Q_DAY11 = [
    mc("JESD204B connects...", ["CPUs to RAM", "High-speed ADCs and DACs to FPGAs over serial lanes", "USB devices", "Two FPGAs over Ethernet"], 1,
       "It replaced wide parallel LVDS buses for data converters."),
    mc("Why do serial links use 8b/10b (or 64b/66b) coding?", ["Encryption", "DC balance, enough transitions for clock recovery, and alignment characters",
                                                              "Compression", "Error correction"], 1, "JESD204B and many Aurora links use 8b/10b; 10G Ethernet uses 64b/66b."),
    mc("Aurora is...", ["An Intel PLL", "A lightweight point-to-point serial link protocol from Xilinx (AMD)", "A DSP filter", "A bus between ARM cores"], 1,
       "Used for fast FPGA-to-FPGA links."),
    mc("A Q1.15 number can hold values from...", ["0 to 1", "-1 to just under +1", "-32768 to 32767", "-2 to 2"], 1,
       "1 sign bit, 15 fraction bits: -1 to 1 - 2^-15."),
    mc("Multiplying two Q1.15 numbers gives...", ["Q1.15 in 16 bits", "Q2.30 in 32 bits", "Q1.31", "An overflow every time"], 1,
       "Integer bits and fraction bits both add. Then round or truncate back to 16 bits, and watch the -1 x -1 case."),
    mc("An FIR filter computes...", ["A running maximum", "A weighted sum of the most recent input samples", "An FFT", "A feedback loop like an IIR"], 1,
       "Each weight is a tap; it maps well onto DSP blocks."),
    mc("A single-event upset (SEU) is...", ["A power failure", "A radiation particle flipping a stored bit", "A timing violation", "A software crash"], 1,
       "TMR masks it; scrubbing repairs configuration memory."),
    mc("Kepler's constellation is described as...", ["A GPS network", "An optical data-relay constellation for real-time space connectivity",
                                                     "Earth-imaging satellites", "A ground-only network"], 1, "From the job listing: 33 satellites launched to date."),
]

GAUNTLET = [
    mc("Bug?", ["= in a clocked block: q2 gets the new q1", "Missing reset", "Wrong edge", "None"], 0,
       "Clocked blocks use <=.", code="always_ff @(posedge clk) begin\n  q1 = d;\n  q2 = q1;\nend"),
    mc("Bug?", ["Missing default: y becomes a latch for sel = 3", "case needs unique", "y should be a wire", "None"], 0,
       "Add default: y = '0;", code="always_comb\n  case (sel)\n    2'd0: y = a;\n    2'd1: y = b;\n    2'd2: y = c;\n  endcase"),
    mc("Should count 0..9. Bug?", ["Off-by-one: it reaches 10", "Missing en", "Should use =", "None"], 0,
       "count < 10 lets 9 become 10. Use count == 9 for the wrap.",
       code="if (count < 10) count <= count + 1;\nelse            count <= 0;"),
    mc("sum is 4 bits, a and b are 4 bits. Bug?", ["The carry is lost", "Needs always_comb", "Signed maths", "None"], 0,
       "Bug #3: width. Use {carry, sum} = a + b;", code="assign sum = a + b;   // and nothing else"),
    mc("Bug?", ["Unsigned multiply: x is treated as unsigned", "p too narrow", "Needs a clock", "None"], 0,
       "One unsigned operand makes the whole multiply unsigned. $signed(y) fixes it.",
       code="logic signed [7:0] x;\nlogic [7:0] y;\nassign p = x * y;"),
    mc("Bug?", ["state has no reset, so it starts as x", "Wrong encoding", "Needs = ", "None"], 0,
       "Bug #5: a register with no reset.", code="always_ff @(posedge clk)\n  state <= next;"),
    mc("Bug?", ["count is assigned in two always blocks", "Missing en", "Wrong width", "None"], 0,
       "Bug #6: multiple drivers.", code="always_ff @(posedge clk) if (clr) count <= 0;\nalways_ff @(posedge clk) if (inc) count <= count + 1;"),
    mc("data takes 2 stages, valid 1. Bug?", ["valid is out of step with data", "data_d too wide", "Missing reset", "None"], 0,
       "Bug #8: delay valid by the same 2 stages.", code="data_d  <= data;\ndata_d2 <= data_d;\nvalid_d <= valid;"),
    mc("flag_a is in clk_a's domain. Bug?", ["No synchroniser: one flop on a crossing", "Should be a latch", "Needs a false path only", "None"], 0,
       "Bug #9: use 2 flops in clk_b's domain (for a level).", code="always_ff @(posedge clk_b)\n  flag_b <= flag_a;"),
    mc("slow_clk = div_cnt[3]. Bug?", ["A clock made from logic: use a clock enable", "div_cnt too small", "Needs =", "None"], 0,
       "Bug #10: run on clk with if (div_cnt == 15) as an enable.", code="always_ff @(posedge slow_clk)\n  led <= ~led;"),
]


def quiz_gate(gid, title, questions):
    return {"id": gid, "type": "quiz", "title": title, "questions": questions}


def record_gate(gid, title, prompt, min_seconds, checklist):
    return {"id": gid, "type": "record", "title": title, "prompt": prompt,
            "min_seconds": min_seconds, "checklist": checklist}


# ------------------------------------------------------------------ old plan (gate templates)
OLD_DAYS = [
    {"id": "d01", "date": "2026-12-24", "title": "Design 1: counting and <=", "phase": "Design",
     "work": "SystemVerilog style (logic, always_comb, always_ff); sync vs async reset; enables. Exercises 6 and 7.",
     "gates": [
         module_gate("d01_counter", "Exercise 6: counter10", ["counter10"]),
         module_gate("d01_shift_good", "Exercise 7: shift_good (with <=)", ["shift_good"]),
         module_gate("d01_shift_bad", "Exercise 7: shift_bad (with =, must collapse)", ["shift_bad"]),
         quiz_gate("d01_quiz", "Quiz: <=, resets, enables", Q_DAY1),
         record_gate("d01_rec", "Explain = vs <=", "Explain blocking vs non-blocking using your shift register, as if to an interviewer.", 60,
                     ["Both run at the clock edge; the difference is when updates become visible",
                      "= updates immediately, so the next line sees the new value",
                      "<= reads every right side first, then updates everything together",
                      "Walked through the a -> b -> c collapse",
                      "Rule: <= in clocked blocks, = in combinational blocks"]),
     ]},
    {"id": "d02", "date": "2026-12-25", "title": "Design 2: enables and FSMs", "phase": "Design",
     "work": "Exercise 8 (tick + blink) and exercise 9 (traffic FSM: Moore, typedef enum, two-block style, default).",
     "gates": [
         module_gate("d02_blink", "Exercise 8: blink with a tick", ["blink"]),
         module_gate("d02_traffic", "Exercise 9: traffic FSM", ["traffic"]),
         quiz_gate("d02_quiz", "Quiz: FSMs, latches, ticks", Q_DAY2),
         record_gate("d02_rec", "Explain clock enables", "Why does your blink use a tick instead of a divided clock?", 60,
                     ["What a tick is: a 1-clock pulse every N clocks",
                      "The whole design stays on one clock",
                      "Problems with divided clocks: new domain, skew, logic routing, timing",
                      "How the led toggles from the tick"]),
     ]},
    {"id": "d03", "date": "2026-12-26", "title": "Design 3: SPI and handshakes", "phase": "Design",
     "work": "Exercise 10 (SPI transmitter) and exercise 11 (valid/ready register).",
     "gates": [
         module_gate("d03_spi", "Exercise 10: spi_tx", ["spi_tx"]),
         module_gate("d03_skid", "Exercise 11: skid_reg", ["skid_reg"]),
         quiz_gate("d03_quiz", "Quiz: SPI and valid/ready", Q_DAY3),
         record_gate("d03_rec", "Explain valid/ready", "Explain the valid/ready rules and how your register never drops data.", 60,
                     ["A word moves when valid && ready on a clock edge",
                      "The sender holds valid and data until accepted",
                      "Why in_ready = !out_valid || out_ready",
                      "What would make it drop or duplicate data"]),
     ]},
    {"id": "d04", "date": "2026-12-27", "title": "Testbench 1: self-checking", "phase": "Testbench",
     "work": "Clock/reset generation, tasks, $error, GTKWave. Make your benches for exercises 6 to 9 self-checking.",
     "gates": [
         tb_gate("d04_tb06", "Your testbench for exercise 6", "tb06", mutant=True),
         tb_gate("d04_tb07", "Your testbench for exercise 7", "tb07", mutant=False),
         tb_gate("d04_tb08", "Your testbench for exercise 8", "tb08", mutant=False),
         tb_gate("d04_tb09", "Your testbench for exercise 9", "tb09", mutant=True),
         quiz_gate("d04_quiz", "Quiz: testbench habits", Q_DAY4),
     ]},
    {"id": "d05", "date": "2026-12-28", "title": "Testbench 2: FIFO and streams", "phase": "Testbench",
     "work": "Exercise 13 (FIFO), then benches for 10, 11 and 13 with random stalls ($urandom) and a queue as the scoreboard.",
     "gates": [
         module_gate("d05_fifo", "Exercise 13: fifo8", ["fifo8"]),
         tb_gate("d05_tb10", "Your testbench for exercise 10", "tb10", mutant=False),
         tb_gate("d05_tb11", "Your testbench for exercise 11", "tb11", mutant=True),
         tb_gate("d05_tb13", "Your testbench for exercise 13", "tb13", mutant=True),
         quiz_gate("d05_quiz", "Quiz: FIFOs", Q_DAY5),
     ]},
    {"id": "d06", "date": "2026-12-29", "title": "Testbench 3: debugging", "phase": "Testbench",
     "work": "Immediate assertions. Break your own designs on purpose (bug checklist 1-10) and find each bug from the waveform.",
     "gates": [
         quiz_gate("d06_quiz", "Bug hunt: find each bug", Q_DAY6),
         record_gate("d06_rec", "Explain your debugging method", "How do you debug a module that gives wrong results? Use a real example from this week.", 90,
                     ["Start from the symptom: what is wrong and when",
                      "Read ports, clocks and resets first",
                      "Use the testbench and waveform to narrow it down",
                      "Find the root cause, fix it, re-run every test",
                      "Gave a real example"]),
     ]},
    {"id": "d07", "date": "2026-12-30", "title": "Timing 1: the model", "phase": "Concepts",
     "work": "Setup and hold, slack equations, skew, jitter, uncertainty, corners. Work the problems by hand.",
     "gates": [
         quiz_gate("d07_quiz", "Slack problems and timing concepts", Q_DAY7),
         record_gate("d07_rec", "Explain setup and hold", "Explain setup and hold time with one register-to-register path.", 90,
                     ["Launch edge, capture edge, Tco, path delay, Tsu, Th",
                      "Setup slack = required time - arrival time",
                      "Hold is checked on the same edge, so the period does not help",
                      "How skew affects each",
                      "How you would fix each kind of violation"]),
     ]},
    {"id": "d08", "date": "2026-12-31", "title": "Timing 2: tools and fixes", "phase": "Concepts",
     "work": "Exercise 12 in Quartus (1-stage vs 2-stage). SDC commands. Setup and hold fixes. Re-run Interstellar and find its critical path.",
     "gates": [
         module_gate("d08_mac", "Exercise 12: mac_1stage and mac_2stage", ["mac_1stage", "mac_2stage"]),
         {"id": "d08_report", "type": "report", "title": "Your Quartus numbers",
          "spec": "Compile both MAC designs in Quartus with the same fast clock in 12_timing.sdc, then re-run Interstellar. Copy the numbers from the Timing Analyzer (slow corner).",
          "fields": [
              {"key": "clock_mhz", "label": "Clock you constrained the MAC designs to (MHz)", "kind": "num"},
              {"key": "mac1_slack", "label": "mac_1stage worst setup slack (ns)", "kind": "num"},
              {"key": "mac2_slack", "label": "mac_2stage worst setup slack (ns)", "kind": "num"},
              {"key": "mac1_fmax", "label": "mac_1stage Fmax (MHz)", "kind": "num"},
              {"key": "mac2_fmax", "label": "mac_2stage Fmax (MHz)", "kind": "num"},
              {"key": "is_slack", "label": "Interstellar worst setup slack (ns)", "kind": "num"},
              {"key": "is_from", "label": "Interstellar critical path: from register", "kind": "text"},
              {"key": "is_to", "label": "Interstellar critical path: to register", "kind": "text"},
          ]},
         quiz_gate("d08_quiz", "Quiz: SDC and fixing paths", Q_DAY8),
         record_gate("d08_rec", "Explain your critical path", "Walk through Interstellar's critical path and how you would make it meet 100 MHz.", 90,
                     ["Named the start and end registers",
                      "What logic sits on the path",
                      "The slack and Fmax numbers",
                      "At least two fixes, with their trade-offs (latency, area)"]),
     ]},
    {"id": "d09", "date": "2027-01-01", "title": "CDC and resets", "phase": "Concepts",
     "work": "Exercise 14 (2-flop and pulse synchronisers). Metastability, MTBF, buses, async FIFOs, set_clock_groups, reset synchroniser.",
     "gates": [
         module_gate("d09_sync2", "Exercise 14a: sync2", ["sync2"]),
         module_gate("d09_pulse", "Exercise 14b: pulse_sync", ["pulse_sync"]),
         quiz_gate("d09_quiz", "Quiz: CDC", Q_DAY9),
         record_gate("d09_rec", "Explain clock domain crossing", "How do you move a single bit, a pulse and a 16-bit value between clock domains?", 90,
                     ["What metastability is and why 2 flops help",
                      "Why a pulse can be lost, and the toggle fix",
                      "Buses: Gray code, handshake or async FIFO",
                      "How the crossing is constrained"]),
     ]},
    {"id": "d10", "date": "2027-01-02", "title": "Interstellar deep-dive", "phase": "Concepts",
     "work": "Read every RTL module. TMR choices and their limits. Build a 2-minute and a 5-minute project story.",
     "gates": [
         quiz_gate("d10_quiz", "Quiz: your own RTL", Q_DAY10),
         {"id": "d10_written", "type": "written", "title": "In your own words",
          "prompts": [
              {"key": "voter", "label": "How does voter.v decide, and what are its limits?", "min_words": 40},
              {"key": "reset", "label": "What does reset_sync.v do, and why release reset synchronously?", "min_words": 40},
              {"key": "uart", "label": "How does uart_rx.v find the middle of each bit?", "min_words": 40},
              {"key": "split", "label": "What exactly did you write, and what did your team and AI write?", "min_words": 30},
          ]},
         record_gate("d10_rec2", "2-minute project story", "Tell the Interstellar story in about 2 minutes.", 110,
                     ["The problem and why autonomy matters", "What you built (plan in, FPGA flies it)",
                      "The TMR idea and the Quartus merging problem", "Your role versus team and AI", "Timing result in numbers"]),
         record_gate("d10_rec5", "5-minute deep dive", "Go deep: architecture, voter, preserve/dont_merge, the burn wait, timing, limits.", 240,
                     ["Architecture: UART, frame receiver, sequencer, displays", "Voter details and why whole-tuple voting",
                      "How you proved all three copies survived", "Why a burn waits one clock",
                      "Timing numbers and the critical path", "Honest limits: single voter, plan not triplicated"]),
     ]},
    {"id": "d11", "date": "2027-01-03", "title": "Resume + Mock 1", "phase": "Concepts",
     "work": "Every resume bullet, Kepler's interfaces, DSP basics. Then a full 30-minute mock interview with Claude.",
     "gates": [
         quiz_gate("d11_quiz", "Quiz: interfaces, DSP, space", Q_DAY11),
         record_gate("d11_rec", "Walk through your resume", "30 seconds on every resume bullet, honest about where your experience stops.", 180,
                     ["O-Hive bullets", "INT8 accelerator", "Video engine", "Embedded work (SPI, I2C)",
                      "Said honestly which skills are hands-on and which are reading only"]),
         {"id": "d11_mock", "type": "mock", "title": "Mock 1 reflection", "spec": "Do a full 30-minute mock with Claude (project, timing, debugging), then rate yourself honestly."},
     ]},
    {"id": "d12", "date": "2027-01-04", "title": "Debug gauntlet + summary", "phase": "Concepts",
     "work": "Exercise 15: 10 buggy modules, 60 seconds each. Fix Mock 1's weak spots. Send the project summary to Bhumi.",
     "gates": [
         {"id": "d12_gauntlet", "type": "gauntlet", "title": "Debug gauntlet (8 of 10, 60 s each)", "questions": GAUNTLET,
          "seconds": 60, "need": 8},
         {"id": "d12_summary", "type": "summary", "title": "Project summary sent to Bhumi",
          "spec": "Paste the summary you sent (200 words or fewer, with a link). Due Jan 5, 10:00 am ET."},
     ]},
    {"id": "d13", "date": "2027-01-05", "title": "Mock 2 + cheat sheet", "phase": "Concepts",
     "work": "Mock 2 with Claude. A one-page cheat sheet. Questions for Spencer. Stop by early evening.",
     "gates": [
         {"id": "d13_mock", "type": "mock", "title": "Mock 2 reflection", "spec": "Second full mock with Claude. Compare with Mock 1."},
         {"id": "d13_cheat", "type": "file", "title": "Cheat sheet written", "path": "cheatsheet.md", "min_words": 150,
          "spec": "Create cheatsheet.md in the repo root: timing equations, CDC rules, bug checklist, your Interstellar numbers. At least 150 words."},
         {"id": "d13_qs", "type": "written", "title": "Questions for Spencer",
          "prompts": [{"key": "q1", "label": "Question 1", "min_words": 6},
                      {"key": "q2", "label": "Question 2", "min_words": 6},
                      {"key": "q3", "label": "Question 3", "min_words": 6}]},
     ]},
    {"id": "d14", "date": "2027-01-06", "title": "Interview day", "phase": "Interview",
     "work": "Call at 10:00 am ET with Spencer Gass. Up by 8, skim the cheat sheet, test camera and screen share by 9:30.",
     "gates": [
         {"id": "d14_reflect", "type": "written", "title": "After the call",
          "prompts": [{"key": "asked", "label": "What did they ask?", "min_words": 20},
                      {"key": "went", "label": "What went well, and what would you do differently?", "min_words": 20}]},
     ]},
]

OLD_GATES = [g for d in OLD_DAYS for g in d["gates"]]

# ------------------------------------------------------------------ the plan
REC_BLOCKING = ["Both run at the clock edge; the difference is when updates become visible",
                "= updates immediately, so the next line sees the new value",
                "<= reads every right side first, then updates everything together",
                "Walked through the a -> b -> c collapse",
                "Rule: <= in clocked blocks, = in combinational blocks"]

DAYS = [
    {"id": "e00", "date": "2026-12-23", "title": "Day 0: exercises 6-14", "phase": "Design",
     "work": "Counter, shift register (<= and =), blink with a tick, traffic FSM, SPI transmitter, valid/ready register, MAC (1 and 2 stage), FIFO, synchronisers. Each module must match the interface below.",
     "gates": [
         module_gate("e00_counter", "Exercise 6: counter10", ["counter10"]),
         module_gate("e00_shift_good", "Exercise 7: shift_good", ["shift_good"]),
         module_gate("e00_shift_bad", "Exercise 7: shift_bad", ["shift_bad"]),
         module_gate("e00_blink", "Exercise 8: blink", ["blink"]),
         module_gate("e00_traffic", "Exercise 9: traffic", ["traffic"]),
         module_gate("e00_spi", "Exercise 10: spi_tx", ["spi_tx"]),
         module_gate("e00_skid", "Exercise 11: skid_reg", ["skid_reg"]),
         module_gate("e00_mac", "Exercise 12: mac_1stage and mac_2stage", ["mac_1stage", "mac_2stage"]),
         module_gate("e00_fifo", "Exercise 13: fifo8", ["fifo8"]),
         module_gate("e00_sync2", "Exercise 14: sync2", ["sync2"]),
         module_gate("e00_pulse", "Exercise 14: pulse_sync", ["pulse_sync"]),
     ]},
    {"id": "e01", "date": "2026-12-24", "title": "Design mastery 1: UART", "phase": "Design",
     "work": "Blocking vs non-blocking, resets, enables, FSM style (enum, two blocks, default), latches. Build a UART transmitter and receiver.",
     "gates": [
         module_gate("e01_uart_tx", "UART transmitter", ["uart_tx"]),
         module_gate("e01_uart_rx", "UART receiver", ["uart_rx"]),
         quiz_gate("e01_quiz_a", "Quiz: <=, resets, enables", Q_DAY1),
         quiz_gate("e01_quiz_b", "Quiz: FSMs, latches, ticks", Q_DAY2),
         record_gate("e01_rec", "Explain = vs <=", "Explain blocking vs non-blocking using a shift register, as if to an interviewer.", 60, REC_BLOCKING),
     ]},
    {"id": "e02", "date": "2026-12-25", "title": "Design mastery 2: CRC and pipelines", "phase": "Design",
     "work": "SPI modes, valid/ready rules, pipelining with valid kept in step with data, LFSR/CRC logic. Build a CRC-16 step and a pipelined MAC with valid.",
     "gates": [
         module_gate("e02_crc", "CRC-16 step", ["crc16"]),
         module_gate("e02_pipe", "Pipelined MAC with valid", ["mac_pipe"]),
         quiz_gate("e02_quiz", "Quiz: SPI and valid/ready", Q_DAY3),
         record_gate("e02_rec", "Explain valid/ready and pipelines", "Explain the valid/ready rules, and how you keep valid in step with data in a pipeline.", 60,
                     ["A word moves when valid && ready on a clock edge",
                      "The sender holds valid and data until accepted",
                      "Why in_ready = !out_valid || out_ready",
                      "Valid must be delayed by the same number of stages as the data"]),
     ]},
    {"id": "e03", "date": "2026-12-26", "title": "Testbench 1: self-checking", "phase": "Testbench",
     "work": "Clock and reset generation, tasks, $error, GTKWave. Make your benches for exercises 6 to 9 check themselves.",
     "gates": [
         tb_gate("e03_tb06", "Your testbench for exercise 6", "tb06", mutant=True),
         tb_gate("e03_tb07", "Your testbench for exercise 7", "tb07", mutant=False),
         tb_gate("e03_tb08", "Your testbench for exercise 8", "tb08", mutant=False),
         tb_gate("e03_tb09", "Your testbench for exercise 9", "tb09", mutant=True),
         quiz_gate("e03_quiz", "Quiz: testbench habits", Q_DAY4),
     ]},
    {"id": "e04", "date": "2026-12-27", "title": "Testbench 2: streams and FIFOs", "phase": "Testbench",
     "work": "Benches for exercises 10, 11 and 13 with random stalls ($urandom) and a queue as the scoreboard. Immediate assertions.",
     "gates": [
         tb_gate("e04_tb10", "Your testbench for exercise 10", "tb10", mutant=False),
         tb_gate("e04_tb11", "Your testbench for exercise 11", "tb11", mutant=True),
         tb_gate("e04_tb13", "Your testbench for exercise 13", "tb13", mutant=True),
         quiz_gate("e04_quiz", "Quiz: FIFOs", Q_DAY5),
     ]},
    {"id": "e05", "date": "2026-12-28", "title": "Debugging", "phase": "Concepts",
     "work": "The bug checklist. Break your own designs on purpose and find each bug from the waveform alone.",
     "gates": [
         quiz_gate("e05_quiz", "Bug hunt", Q_DAY6),
         record_gate("e05_rec", "Explain your debugging method", "How do you debug a module that gives wrong results? Use a real example from this week.", 90,
                     ["Start from the symptom: what is wrong and when", "Read ports, clocks and resets first",
                      "Use the testbench and waveform to narrow it down", "Find the root cause, fix it, re-run every test",
                      "Gave a real example"]),
     ]},
    {"id": "e06", "date": "2026-12-29", "title": "Timing 1: the model", "phase": "Concepts",
     "work": "Setup and hold, slack equations, skew, jitter, uncertainty, corners, Fmax. Work problems by hand.",
     "gates": [
         quiz_gate("e06_quiz", "Slack problems and timing concepts", Q_DAY7),
         record_gate("e06_rec", "Explain setup and hold", "Explain setup and hold time with one register-to-register path.", 90,
                     ["Launch edge, capture edge, Tco, path delay, Tsu, Th", "Setup slack = required time - arrival time",
                      "Hold is checked on the same edge, so the period does not help", "How skew affects each",
                      "How you would fix each kind of violation"]),
     ]},
    {"id": "e07", "date": "2026-12-30", "title": "Timing 2: tools and fixes", "phase": "Concepts",
     "work": "Compile both MAC designs in Quartus and compare slack. SDC commands. Setup and hold fixes. Re-run Interstellar and find its critical path.",
     "gates": [
         dict(next(g for g in OLD_GATES if g["id"] == "d08_report"), id="e07_report"),
         quiz_gate("e07_quiz", "Quiz: SDC and fixing paths", Q_DAY8),
         record_gate("e07_rec", "Explain your critical path", "Walk through Interstellar's critical path and how you would make it meet 100 MHz.", 90,
                     ["Named the start and end registers", "What logic sits on the path", "The slack and Fmax numbers",
                      "At least two fixes, with their trade-offs (latency, area)"]),
     ]},
    {"id": "e08", "date": "2026-12-31", "title": "CDC and resets", "phase": "Concepts",
     "work": "Metastability, MTBF, pulse and bus crossings, async FIFOs with Gray pointers, set_clock_groups, reset synchronisers.",
     "gates": [
         quiz_gate("e08_quiz", "Quiz: CDC", Q_DAY9),
         record_gate("e08_rec", "Explain clock domain crossing", "How do you move a single bit, a pulse and a 16-bit value between clock domains?", 90,
                     ["What metastability is and why 2 flops help", "Why a pulse can be lost, and the toggle fix",
                      "Buses: Gray code, handshake or async FIFO", "How the crossing is constrained"]),
     ]},
    {"id": "e09", "date": "2027-01-01", "title": "Interstellar deep-dive", "phase": "Concepts",
     "work": "Every RTL module. TMR choices and their limits. A 2-minute and a 5-minute project story.",
     "gates": [
         quiz_gate("e09_quiz", "Quiz: your own RTL", Q_DAY10),
         dict(next(g for g in OLD_GATES if g["id"] == "d10_written"), id="e09_written"),
         dict(next(g for g in OLD_GATES if g["id"] == "d10_rec2"), id="e09_rec2"),
         dict(next(g for g in OLD_GATES if g["id"] == "d10_rec5"), id="e09_rec5"),
     ]},
    {"id": "e10", "date": "2027-01-02", "title": "Final study day: gauntlet + Mock 1", "phase": "Concepts",
     "work": "Resume bullets, Kepler's interfaces and DSP basics. Debug gauntlet. Full mock with Claude. Send the project summary to Bhumi.",
     "gates": [
         quiz_gate("e10_quiz", "Quiz: interfaces, DSP, space", Q_DAY11),
         {"id": "e10_gauntlet", "type": "gauntlet", "title": "Debug gauntlet", "questions": GAUNTLET, "seconds": 60, "need": 8},
         dict(next(g for g in OLD_GATES if g["id"] == "d11_rec"), id="e10_rec"),
         dict(next(g for g in OLD_GATES if g["id"] == "d11_mock"), id="e10_mock"),
         dict(next(g for g in OLD_GATES if g["id"] == "d12_summary"), id="e10_summary"),
     ]},
    {"id": "e11", "date": "2027-01-05", "title": "Warm-up: Mock 2 + cheat sheet", "phase": "Review",
     "work": "Light day, no new material. Mock 2 with Claude, a one-page cheat sheet, questions for Spencer. Early night.",
     "gates": [
         dict(next(g for g in OLD_GATES if g["id"] == "d13_mock"), id="e11_mock"),
         dict(next(g for g in OLD_GATES if g["id"] == "d13_cheat"), id="e11_cheat"),
         dict(next(g for g in OLD_GATES if g["id"] == "d13_qs"), id="e11_qs"),
     ]},
    {"id": "e12", "date": "2027-01-06", "title": "Interview day", "phase": "Interview",
     "work": "Call at 10:00 am ET with Spencer Gass. Up by 8, skim the cheat sheet, test camera and screen share by 9:30.",
     "gates": [dict(next(g for g in OLD_GATES if g["id"] == "d14_reflect"), id="e12_reflect")]},
]
