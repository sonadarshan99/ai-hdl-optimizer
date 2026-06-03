module bad_design(
    input clk,
    input enable,
    output reg [3:0] count
);

always @(enable)
begin

    if(enable)

        count = count + 1;

end

endmodule