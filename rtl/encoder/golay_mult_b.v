module golay_mult_b (
    input wire      [11 : 0] i_vec,
    output wire     [11 : 0] o_vec
);

reg [11:0] B_MATRIX [0:11];

initial begin
    B_MATRIX[0]  = 12'h98F;
    B_MATRIX[1]  = 12'h4E7;
    B_MATRIX[2]  = 12'h357;
    B_MATRIX[3]  = 12'hBE2;
    B_MATRIX[4]  = 12'hDD1;
    B_MATRIX[5]  = 12'h7CC;
    B_MATRIX[6]  = 12'h53D;
    B_MATRIX[7]  = 12'h2BE;
    B_MATRIX[8]  = 12'h87B;
    B_MATRIX[9]  = 12'hE74;
    B_MATRIX[10] = 12'hF1A;
    B_MATRIX[11] = 12'hEA9;
end

generate
    genvar i_x;
    for (i_x = 0; i_x < 12; i_x = i_x + 1) begin
        assign o_vec[11 - i_x] = ^{i_vec & B_MATRIX[i_x]};
    end
endgenerate

endmodule