// tb_and_ctrl.v - self-checking testbench. Reads input/practice-data.csv-derived vectors
// from sim/vectors.mem (format: reset enable a b expected, one hex nibble-packed line each).
`timescale 1ns/1ps
module tb_and_ctrl;
    reg reset, enable, input_a, input_b;
    wire y;
    reg [4:0] vec [0:15];
    integer i, errors;
    and_ctrl dut(.reset(reset), .enable(enable), .input_a(input_a), .input_b(input_b), .y(y));

    initial begin
        $dumpfile("sim/waves.vcd");
        $dumpvars(0, tb_and_ctrl);
        $readmemb("sim/vectors.mem", vec);
        errors = 0;
        $display("time_ns,case,reset,enable,input_a,input_b,expected,observed,result");
        for (i = 0; i < 16; i = i + 1) begin
            {reset, enable, input_a, input_b} = vec[i][4:1];
            #5;                                   // sample 5 ns after inputs change
            if (y === vec[i][0]) $display("%0d,T%02d,%b,%b,%b,%b,%b,%b,PASS", $time, i+1, reset, enable, input_a, input_b, vec[i][0], y);
            else begin errors = errors + 1;
                $display("%0d,T%02d,%b,%b,%b,%b,%b,%b,FAIL", $time, i+1, reset, enable, input_a, input_b, vec[i][0], y); end
            #5;                                   // 10 ns per vector
        end
        // Synthetic extra case S01: missing (unknown) input_b -> output must be X, not silently 0/1
        reset = 0; enable = 1; input_a = 1; input_b = 1'bx; #5;
        $display("%0d,S01,%b,%b,%b,%b,x,%b,%s", $time, reset, enable, input_a, input_b, y, (y === 1'bx) ? "PASS" : "FAIL");
        #5;
        $display("TOTAL_ERRORS=%0d", errors);
        $finish;
    end
endmodule
