module golay_err_gen (
    input  wire [11:0] i_syn, i_q, i_res_syn, i_res_q,
    input  wire [3:0]  i_w_syn, i_w_q, i_idx_syn, i_idx_q,
    input  wire        i_found_syn, i_found_q,
    output wire [23:0] o_err,
    output wire        o_uncorrectable
);

wire [11:0] u_idx_syn;
wire [11:0] u_idx_q;

assign u_idx_syn = 12'b1 << (11 - i_idx_syn);
assign u_idx_q   = 12'b1 << (11 - i_idx_q);

wire [23:0] e1, e2, e3, e4;

assign e1 = {12'b0, i_syn};
assign e2 = {u_idx_syn, i_res_syn};
assign e3 = {i_q, 12'b0};
assign e4 = {i_res_q, u_idx_q};

wire cond1, cond2, cond3, cond4;
wire won1, won2, won3, won4;

assign cond1 = (i_w_syn <= 4'd3);
assign cond2 = i_found_syn;
assign cond3 = (i_w_q <= 4'd3);
assign cond4 = i_found_q;

assign won1 = cond1;
assign won2 = cond2 & ~won1;
assign won3 = cond3 & ~won1 & ~won2;
assign won4 = cond4 & ~won1 & ~won2 & ~won3;

assign o_uncorrectable = ~(won1 | won2 | won3 | won4);

assign o_err = (e1 & {24{won1}}) | (e2 & {24{won2}}) |
               (e3 & {24{won3}}) | (e4 & {24{won4}});

endmodule