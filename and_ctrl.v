// and_ctrl.v - fictional practice controller (SYNTHETIC). Zero-delay RTL model.
// y = 1 only when enable=1, input_a=1, input_b=1 AND reset=0 (reset dominates).
module and_ctrl (
    input  wire reset,
    input  wire enable,
    input  wire input_a,
    input  wire input_b,
    output wire y
);
    assign y = (~reset) & enable & input_a & input_b;
endmodule
