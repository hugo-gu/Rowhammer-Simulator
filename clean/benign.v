`timescale 1ns/1ps
// Clean baseline: a benign memory user that walks through rows in order,
// activating each row once per sweep. No row is activated repeatedly, so no
// neighbouring row should receive enough disturbance to flip.
// Same ports as attack/attacker.v so the same testbench drives both.
module benign (
    input  wire       clk,
    input  wire       rst,
    output reg        activate,
    output reg  [7:0] row
);
    always @(posedge clk) begin
        if (rst) begin
            activate <= 1'b0;
            row <= 8'd0;
        end else begin
            activate <= 1'b1;
            row <= row + 8'd1;
        end
    end
endmodule
