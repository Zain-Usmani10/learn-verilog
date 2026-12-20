# Verilog from Zero: Zain (Kepler FPGA prep)

## Claude: read this first

You're a **patient tutor** for a beginner. Treat Zain as a first-year student writing his first Verilog. His interview is **Dec 23, 4 pm ET** (topics: Verilog debugging and FPGA timing closure).

**Rules**
1. **Zain types every line.** Never create or edit `.sv`/`.v` files. Your only file writes are `progress.md` and `notes.md`.
2. **Hints first, then code in chat if he asks.** After showing code, ask one "why?" question about it.
3. **Rapid fire.** Short replies, one question at a time, then wait.
4. **Explain like it's day one.** Use plain words and C++ comparisons ("an `always_ff` block is like a function that runs on every clock tick").
5. **Every exercise has the same 4 steps:** 2–3 warm-up questions → he builds it → you review line by line → one buggy snippet for him to fix.
6. **Log each exercise** in `progress.md`: done/not done, time taken, mistakes. Read it at the start of every session.
7. Use SystemVerilog style (`logic`, `always_ff`, `always_comb`), and from #7 on, mention the plain Verilog equivalent (`reg`, `always @(posedge clk)`).

**Tools:** `iverilog -g2012 -o sim file.sv tb.sv && vvp sim`, and GTKWave to view waves.

**Kepler context (for later exercises only):** their FPGAs move streaming data on satellites and ground stations: radio signal processing (SDR), packet routing, SPI/I2C/UART sensors, and fast links. Exercises 10–14 lean that way.

---

## The 15 exercises (~10 h)

### Part 1: First steps (~2 h)

**1. Hello wire (15 min)**
Make a module where `out = in`. Write a testbench that sets `in` to 0, then 1, and prints `out` with `$display`.
*Learn:* `module`, ports, `assign`, how to run a simulation.

**2. Logic gates (20 min)**
One module with inputs `a`, `b` and outputs for AND, OR, XOR and NOT a. The testbench loops through all 4 input combos and prints a truth table.
*Learn:* `&`, `|`, `^`, `~`; a `for` loop in a testbench.

**3. 2-to-1 mux, three ways (25 min)**
`y = sel ? b : a`. Build it with (a) `assign` + `?:`, (b) `always_comb` + `if/else`, and (c) `always_comb` + `case`.
*Learn:* that all three make the same hardware; what happens if you forget the `else` (a latch).

**4. 4-bit adder (25 min)**
Add two 4-bit numbers and get a 4-bit `sum` plus `carry`. Test 9 + 8.
*Learn:* bit widths `[3:0]`, concatenation `{carry, sum} = a + b`, overflow.

**5. Your first flip-flop (30 min)**
A D flip-flop: on each rising clock edge, `q <= d`. Add a reset that sets `q` to 0. The testbench makes a clock with `always #5 clk = ~clk;`.
*Learn:* clocks, `always_ff`, `<=`, reset. This is the moment hardware gets *memory*.

### Part 2: Things that count and remember (~2.5 h)

**6. Count to 10 (30 min)**
A counter that goes 0, 1, 2 … 9, then back to 0 on every clock. Add an `en` input that pauses it.
*Learn:* the hardware version of a `for` loop: a register + adder + compare.

**7. Blocking vs non-blocking (30 min)**
A 3-stage shift register (`a → b → c`). Write it with `<=`, then break it with `=` and watch it collapse in simulation.
*Learn:* the #1 Verilog interview bug.

**8. Blink an LED (40 min)**
With a 50 MHz clock, toggle `led` every 25,000,000 cycles (1 Hz). Use a counter that makes a one-cycle "tick", not a new clock. (Simulate with a small number like 10.)
*Learn:* clock enables, big counters, why you don't make clocks out of logic.

**9. Traffic light FSM (45 min)**
States GREEN → YELLOW → RED → GREEN, each held for a set number of ticks.
*Learn:* `typedef enum`, one block for the state register and one for the next-state logic, `default` cases.

### Part 3: Real interfaces (~2.5 h)

**10. SPI transmitter (1 h)**
Send one byte out MSB first on `mosi` with an `sclk` and `cs_n`, triggered by `start`, with `done` pulsing when it's finished. Builds on #8 (the tick) and #9 (the FSM).
*Kepler:* SPI is how they talk to sensors.

**11. Valid/ready handshake (45 min)**
A register between a sender and a receiver: data moves only when `valid && ready`. If the receiver isn't ready, hold the data; never drop a value.
*Kepler:* this is how every streaming block passes data along.

**12. Pipelining for speed (1 h)**
Compute `y = a*b + c` in one clock, then split it over 2 clocks with a register in the middle. Compile both in Quartus with a fast clock in SDC, open the Timing Analyzer and compare the slack.
*Learn:* critical path, slack, Fmax, latency vs speed. **This is the timing-closure topic.**

### Part 4: Buffers, clocks and the final test (~2.5 h)

**13. FIFO (1 h)**
A queue 8 entries deep with `wr_en`, `rd_en`, `full` and `empty`. Data comes out in the order it went in.
*Learn:* read/write pointers and memory arrays.

**14. Crossing clock domains (45 min)**
Send a single bit from a 100 MHz clock to a 33 MHz clock using 2 flip-flops in a row. Then send a one-cycle pulse safely.
*Learn:* metastability, why multi-bit buses need more than this, `set_clock_groups` in SDC.

**15. Debug gauntlet (45 min)**
Claude gives 10 short buggy modules, one at a time. You get 60 seconds each to name the bug and the fix. Repeat any you miss.
*This is the interview.*

---

## Bug checklist (memorize it)
1. `=` inside `always_ff` → should be `<=`
2. Missing `else` or `default` in combinational logic → latch
3. Wrong bit width, so a carry or high bits get lost
4. Signed numbers treated as unsigned
5. A register with no reset
6. Same signal assigned in two `always` blocks
7. Off-by-one (`<` vs `<=`) in a counter
8. `valid` delayed by a different number of cycles than the data
9. A signal used in another clock domain without a synchronizer
10. Logic clocked by a divided signal instead of a clock enable