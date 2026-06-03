// =================================================================
// 1. TOP-LEVEL MODULE: ExecutionStage
// =================================================================
module ExecutionStage (
    input clk,
    input rst_n,
    input [3:0] opcode,
    input [31:0] operand_A,
    input [31:0] operand_B,
    output [31:0] alu_result,
    output zero_flag
);

    wire [2:0] alu_control_sig;

    // Instantiation 1: Control Decoder (Child 1)
    ALUControl control_unit (
        .opcode(opcode),
        .alu_signal(alu_control_sig)
    );

    // Instantiation 2: Main Processing Core (Child 2)
    ALUCore processing_core (
        .clk(clk),
        .rst_n(rst_n),
        .control(alu_control_sig),
        .A(operand_A),
        .B(operand_B),
        .result(alu_result),
        .zero(zero_flag)
    );

endmodule


// =================================================================
// 2. SUB-MODULE: ALUControl (Child of ExecutionStage)
// =================================================================
module ALUControl (
    input [3:0] opcode,
    output reg [2:0] alu_signal
);
    always @(*) begin
        case (opcode)
            4'b0000: alu_signal = 3'b010; // Add
            4'b0001: alu_signal = 3'b110; // Subtract
            4'b0010: alu_signal = 3'b000; // AND
            4'b0011: alu_signal = 3'b001; // OR
            4'b0100: alu_signal = 3'b100; // Multiply
            default: alu_signal = 3'b111; // NOP
        endcase
    end
endmodule


// =================================================================
// 3. SUB-MODULE: ALUCore (Child of ExecutionStage, Parent to leaf nodes)
// =================================================================
module ALUCore (
    input clk,
    input rst_n,
    input [2:0] control,
    input [31:0] A,
    input [31:0] B,
    output reg [31:0] result,
    output zero
);

    wire [31:0] sum_out;
    wire [31:0] mul_out;

    // Nested Instantiation A: Adder Unit (Grandchild A)
    CarryLookaheadAdder adder_inst (
        .x(A),
        .y(B),
        .cin(control[2]), // Controlled subtraction dynamic carry-in
        .sum(sum_out)
    );

    // Nested Instantiation B: Multiplier Unit (Grandchild B)
    Multiplier mul_inst (
        .clk(clk),
        .rst_n(rst_n),
        .data_A(A),
        .data_B(B),
        .product(mul_out)
    );

    always @(*) begin
        case (control)
            3'b010:  result = sum_out;
            3'b110:  result = sum_out;
            3'b000:  result = A & B;
            3'b001:  result = A | B;
            3'b100:  result = mul_out;
            default: result = 32'h0;
        endcase
    end

    assign zero = (result == 32'h0);

endmodule


// =================================================================
// 4. LEAF MODULE: CarryLookaheadAdder (Grandchild of ExecutionStage)
// =================================================================
module CarryLookaheadAdder (
    input [31:0] x,
    input [31:0] y,
    input cin,
    output [31:0] sum
);
    // Simplified behavioral modeling for demo hierarchy nesting
    assign sum = x + y + cin;
endmodule


// =================================================================
// 5. LEAF MODULE: Multiplier (Grandchild of ExecutionStage)
// =================================================================
module Multiplier (
    input clk,
    input rst_n,
    input [31:0] data_A,
    input [31:0] data_B,
    output reg [31:0] product
);
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            product <= 32'h0;
        end else begin
            product <= data_A * data_B;
        end
    end
endmodule