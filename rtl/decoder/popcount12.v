module popcount12 (
    input wire [11 : 0] i_vec,

    output wire [3 : 0] o_weight
);

wire [3 : 0] acc [0 : 12];

assign acc[0] = 4'b0;

generate
    genvar i_x;
    for (i_x = 0; i_x < 12; i_x = i_x + 1) begin
        assign acc[i_x + 1] = acc[i_x] + i_vec[i_x];
    end
endgenerate

assign o_weight = acc[12];

endmodule