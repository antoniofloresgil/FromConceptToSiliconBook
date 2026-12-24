// The same self-checking test runs on the RTL and on the routed gates.
// run.py passes the period requested in constraints.sdc, so the recorded switching
// activity belongs to the frequency used for the power estimate.
`timescale 1ns/1ps
module tb_accumulator;
  real period = 1.0;
  logic Clk = 0;
  always #(period / 2) Clk = ~Clk;
  logic Reset = 1, Enable = 0, Clear = 0, Valid, Overflow;
  logic [15:0] A = 0, B = 0, Sum;
  accumulator dut (.*);

  localparam int CYCLES = 2000;
  int seed;
  logic [17:0] total;
  logic [15:0] expected = 0;
  logic valid, overflow;

  initial begin
    void'($value$plusargs("PERIOD=%f", period));
    seed = 2026;
    if ($value$plusargs("SEED=%d", seed)) $display("seed %0d", seed);
    void'($urandom(seed));
    repeat (2) @(negedge Clk);
    $dumpfile("activity.vcd");
    $dumpvars(0, dut);
    for (int n = 0; n < CYCLES; n++) begin
      Reset  = (n % 89 == 0);
      Clear  = (n % 37 == 0);
      Enable = 1'($urandom);
      A      = 16'($urandom);
      B      = 16'($urandom);
      total    = 18'(expected) + 18'(A) + 18'(B);
      valid    = Enable && !Reset && !Clear;
      overflow = valid && total[16];
      if (Reset || Clear) expected = 0;
      else if (Enable)    expected = total[15:0];
      @(negedge Clk);
      if (Sum !== expected || Valid !== valid || Overflow !== overflow)
        $fatal(1, "mismatch in cycle %0d", n);
    end
    $display("PASS accumulator: %0d checked cycles", CYCLES);
    $finish;
  end
endmodule
