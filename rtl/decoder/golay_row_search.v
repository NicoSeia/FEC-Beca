module golay_row_search (
    input wire  [11 : 0]    i_vec,

    output wire             o_found,
    output wire [3 : 0]     o_idx,
    output wire [11 : 0]    o_res
);

wire [11 : 0] b_row [0 : 11];

generate
    genvar i_x;
    for (i_x = 0; i_x < 12; i_x = i_x + 1) begin
        wire [11 : 0] u_i;
        assign u_i = 12'b1 << (11 - i_x);

        golay_mult_b u_golay_mult_b (
            .i_vec(u_i),
            .o_vec(b_row[i_x])
        );
        
    end
endgenerate

wire [11 : 0] b_row_xor [0 : 11];

generate
    genvar i_b;
    for (i_b = 0; i_b < 12; i_b = i_b + 1) begin
        assign b_row_xor[i_b] = i_vec ^ b_row[i_b];
    end
endgenerate

wire [3 : 0] weight [0 : 11];

generate
    genvar i_p;
    for (i_p = 0; i_p < 12; i_p = i_p + 1) begin
        popcount12 u_popcount12 (
            .i_vec(b_row_xor[i_p]),
            .o_weight(weight[i_p])
        );
    end
endgenerate

wire found [0 : 11];

generate
    genvar i_f;
    for (i_f = 0; i_f < 12; i_f = i_f + 1) begin
        assign found[i_f] = (weight[i_f] <= 4'd2);
    end
endgenerate

wire it_happened_before [0:12];
wire won [0:11];
assign it_happened_before[0] = 1'b0;

generate
    genvar i_h;
    for (i_h = 0; i_h < 12; i_h = i_h + 1) begin
        assign it_happened_before[i_h + 1] = it_happened_before[i_h] | found[i_h];
    end
endgenerate

generate
    genvar i_w;
    for (i_w = 0; i_w < 12; i_w = i_w + 1) begin
        assign won[i_w] = found[i_w] & ~it_happened_before[i_w];
    end
endgenerate

assign o_found = it_happened_before[12];

assign o_idx = (won[0]  * 4'd0)  + (won[1]  * 4'd1)  +
               (won[2]  * 4'd2)  + (won[3]  * 4'd3)  +
               (won[4]  * 4'd4)  + (won[5]  * 4'd5)  +
               (won[6]  * 4'd6)  + (won[7]  * 4'd7)  +
               (won[8]  * 4'd8)  + (won[9]  * 4'd9)  +
               (won[10] * 4'd10) + (won[11] * 4'd11);

assign o_res = (b_row_xor[0]  & {12{won[0]}})  |
               (b_row_xor[1]  & {12{won[1]}})  |
               (b_row_xor[2]  & {12{won[2]}})  |
               (b_row_xor[3]  & {12{won[3]}})  |
               (b_row_xor[4]  & {12{won[4]}})  |
               (b_row_xor[5]  & {12{won[5]}})  |
               (b_row_xor[6]  & {12{won[6]}})  |
               (b_row_xor[7]  & {12{won[7]}})  |
               (b_row_xor[8]  & {12{won[8]}})  |
               (b_row_xor[9]  & {12{won[9]}})  |
               (b_row_xor[10] & {12{won[10]}}) |
               (b_row_xor[11] & {12{won[11]}});

endmodule