# Progress

Interview: Dec 23, 4 pm ET

| # | Exercise | Status | Time | Mistakes |
|---|---|---|---|---|
| 1 | Hello wire | Done: design + TB, sim passes | ~5 min design, ~1 h TB (first testbench ever) | `;` instead of `,` in port list; `assign` direction reversed (`in = out`); `end module` (two words); `;` after `endmodule`. TB: declared `in` as `wire` (needs `reg`, since `initial` writes it); `$display` without brackets and format; didn't know how to instantiate; PowerShell 5 doesn't support `&&` |
| 2 | Logic gates | Done: design + TB, truth table correct | ~10 min design, ~1.5 h TB | Typed `OR` instead of `\|`; used gate primitives (`xor g3(...)`) instead of `assign`, fixed. Concept: thought `&&` on buses checks equality (it's "both non-zero"); `!a` gives 1 bit, not a bus. TB: used `&&` to mask bits; `for` loop missing its start part; `$finish` without `;` (error reported on the next line); `%t` used as a tab; assignment direction reversed (`i[0] = b`), causing an infinite loop; printed `i` bits instead of `a`/`b`; `$display` before `#10`, so outputs lagged one row; forgot to save before rerunning |
| 3 | 2-to-1 mux (3 ways) | Designs done + bug hunt passed, TB pending | ~2 h (mostly concept Q&A) | `if` outside an `always` block; `sel` inputs swapped (`sel=1` picked `a`); redundant `else if (!sel)`; forgot `output reg` and `endmodule` in mux_if; missing `default` in case; wrote `x` instead of `1'bx`; bug hunt: found missing `2'b11` branch but didn't name it a latch, and wrote `2'bxx` for a 1-bit `y`. Concepts covered: latch vs flop, `=` vs `<=` in comb blocks, why `reg` isn't memory, wire vs reg by driver |
| 4 | 4-bit adder | Done: design + exhaustive TB (all 256 combos correct) | ~25 min design, ~25 min TB | Width after the name (`a [3:0]`) instead of before; typo `ouput`; repeated `wire` after commas; missing `endmodule`; arithmetic slip on wraparound (300 wraps to 44, not 55). Bug hunt: found the lost carry, but blamed `sum`'s width instead of `total`'s and didn't state the fix. TB: exhaustive 256-case loop using `i >> 4` and truncation, worked first run; asked about `2**8` and truncation |
| 5 | D flip-flop | Design done (correct first try), bug hunt: found the `=` but didn't know why it's wrong, TB pending | ~5 min | Mixed `always_ff` with plain-Verilog `reg` (style only); didn't know why a flop needs a reset; bug hunt: spotted `=` in a clocked block, but the reason is saved for exercise 7 |

**Plan note:** Zain chose to finish all Stage 1 designs (01–05) first, then write the 5 testbenches together.
