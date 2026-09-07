module golay_decoder (
    input  wire        i_clk, i_rst,
    input  wire [23:0] i_rx,
    output reg  [11:0] o_msg,
    output reg  [23:0] o_err,
    output reg         o_corrected,
    output reg         o_uncorrectable
);

// ETAPA 1 (E1) - golay_syndrome
wire [11:0] s_comb;

golay_syndrome u_golay_syndrome (
    .i_rx(i_rx),
    .o_syn(s_comb)
);

reg [11:0] s_reg1;
reg [23:0] r_reg1;

// ETAPA 2 (E2) - popcount(s), row_search(s), mult_b(s)->q, popcount(q), row_search(q)
wire [3:0]  w_s_comb;
wire        found_s_comb;
wire [3:0]  idx_s_comb;
wire [11:0] res_s_comb;

wire [11:0] q_comb;

wire [3:0]  w_q_comb;
wire        found_q_comb;
wire [3:0]  idx_q_comb;
wire [11:0] res_q_comb;

popcount12 u_popcount12 (
    .i_vec(s_reg1),
    .o_weight(w_s_comb)
);

golay_row_search u_golay_row_search (
    .i_vec(s_reg1),
    .o_found(found_s_comb),
    .o_idx(idx_s_comb),
    .o_res(res_s_comb)
);

golay_mult_b u_golay_mult_b (
    .i_vec(s_reg1),
    .o_vec(q_comb)
);

popcount12 u_popcount12_q (
    .i_vec(q_comb),
    .o_weight(w_q_comb)
);

golay_row_search u_golay_row_search_q (
    .i_vec(q_comb),
    .o_found(found_q_comb),
    .o_idx(idx_q_comb),
    .o_res(res_q_comb)
);

reg [11:0] s_reg2;
reg [23:0] r_reg2;
reg [3:0]  w_s_reg2, w_q_reg2;
reg [11:0] q_reg2;
reg        found_s_reg2, found_q_reg2;
reg [3:0]  idx_s_reg2, idx_q_reg2;
reg [11:0] res_s_reg2, res_q_reg2;

// ETAPA 3 (E3) - golay_err_gen, golay_correct
wire [23:0] err_comb;
wire        uncorrectable_comb;

wire [23:0] cw_comb;
wire [11:0] msg_comb;
wire        corrected_comb;

golay_err_gen u_golay_err_gen (
    .i_syn(s_reg2),
    .i_q(q_reg2),
    .i_res_syn(res_s_reg2),
    .i_res_q(res_q_reg2),
    .i_w_syn(w_s_reg2),
    .i_w_q(w_q_reg2),
    .i_idx_syn(idx_s_reg2),
    .i_idx_q(idx_q_reg2),
    .i_found_syn(found_s_reg2),
    .i_found_q(found_q_reg2),
    .o_err(err_comb),
    .o_uncorrectable(uncorrectable_comb)
);

golay_correct u_golay_correct (
    .i_rx(r_reg2),
    .i_err(err_comb),
    .o_cw(cw_comb),
    .o_msg(msg_comb),
    .o_corrected(corrected_comb)
);

// Un unico always con todos los registros
always @(posedge i_clk) begin
    if (i_rst) begin
        s_reg1          <= 12'b0;
        r_reg1          <= 24'b0;

        s_reg2          <= 12'b0;
        r_reg2          <= 24'b0;
        w_s_reg2        <= 4'b0;
        w_q_reg2        <= 4'b0;
        q_reg2          <= 12'b0;
        found_s_reg2    <= 1'b0;
        found_q_reg2    <= 1'b0;
        idx_s_reg2      <= 4'b0;
        idx_q_reg2      <= 4'b0;
        res_s_reg2      <= 12'b0;
        res_q_reg2      <= 12'b0;

        o_msg           <= 12'b0;
        o_err           <= 24'b0;
        o_corrected     <= 1'b0;
        o_uncorrectable <= 1'b0;
    end
    else begin
        // --- captura de E1 -> entra a E2 ---
        s_reg1 <= s_comb;
        r_reg1 <= i_rx;

        // --- captura de E2 -> entra a E3 ---
        s_reg2          <= s_reg1;
        r_reg2          <= r_reg1;
        w_s_reg2        <= w_s_comb;
        w_q_reg2        <= w_q_comb;
        q_reg2          <= q_comb;
        found_s_reg2    <= found_s_comb;
        found_q_reg2    <= found_q_comb;
        idx_s_reg2      <= idx_s_comb;
        idx_q_reg2      <= idx_q_comb;
        res_s_reg2      <= res_s_comb;
        res_q_reg2      <= res_q_comb;

        // --- captura de E3 -> salidas finales ---
        o_msg           <= msg_comb;
        o_err           <= err_comb;
        o_corrected     <= corrected_comb & ~uncorrectable_comb;
        o_uncorrectable <= uncorrectable_comb;
    end
end

endmodule