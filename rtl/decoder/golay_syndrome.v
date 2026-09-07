module golay_syndrome (
    input wire  [23 : 0] i_rx,

    output wire [11 : 0] o_syn
);

wire [11 : 0] rx_msg;
wire [11 : 0] rx_par;
wire [11 : 0] reg_mult_b;

assign rx_msg = i_rx[23 : 12];
assign rx_par = i_rx[11 : 0];

golay_mult_b u_golay_mult_b (
    .i_vec(rx_msg),
    .o_vec(reg_mult_b)
);

assign o_syn = reg_mult_b ^ rx_par;

endmodule