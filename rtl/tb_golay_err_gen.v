`timescale 1ns/1ps

module tb_golay_err_gen;

    reg  [11:0] syn, q, res_syn, res_q;
    reg  [3:0]  w_syn, w_q, idx_syn, idx_q;
    reg         found_syn, found_q;
    wire [23:0] err;
    wire        uncorrectable;

    golay_err_gen dut (
        .i_syn(syn), .i_q(q),
        .i_res_syn(res_syn), .i_res_q(res_q),
        .i_w_syn(w_syn), .i_w_q(w_q),
        .i_idx_syn(idx_syn), .i_idx_q(idx_q),
        .i_found_syn(found_syn), .i_found_q(found_q),
        .o_err(err), .o_uncorrectable(uncorrectable)
    );

    initial begin
        // --- Caso 1: w(s)<=3, gana sin importar el resto ---
        syn = 12'h0AA; q = 12'h000; res_syn = 12'h000; res_q = 12'h000;
        w_syn = 4'd2; w_q = 4'd10; idx_syn = 4'd0; idx_q = 4'd0;
        found_syn = 1'b0; found_q = 1'b0;
        #10;
        if (err === 24'h0000AA && uncorrectable === 1'b0)
            $display("Caso1 OK: err=0x%06h uncorrectable=%b", err, uncorrectable);
        else
            $display("Caso1 FALLO: err=0x%06h uncorrectable=%b (esperado 0x0000AA, 0)", err, uncorrectable);

        // --- Caso 2: w(s)>3, found_syn=1 ---
        syn = 12'h000; w_syn = 4'd5; found_syn = 1'b1; idx_syn = 4'd11; res_syn = 12'h003;
        w_q = 4'd10; found_q = 1'b0;
        #10;
        if (err === 24'h001003 && uncorrectable === 1'b0)
            $display("Caso2 OK: err=0x%06h uncorrectable=%b", err, uncorrectable);
        else
            $display("Caso2 FALLO: err=0x%06h uncorrectable=%b (esperado 0x001003, 0)", err, uncorrectable);

        // --- Caso 3: w(s)>3, found_syn=0, w(q)<=3 ---
        w_syn = 4'd5; found_syn = 1'b0;
        q = 12'h0F0; w_q = 4'd2; found_q = 1'b0;
        #10;
        if (err === 24'h0F0000 && uncorrectable === 1'b0)
            $display("Caso3 OK: err=0x%06h uncorrectable=%b", err, uncorrectable);
        else
            $display("Caso3 FALLO: err=0x%06h uncorrectable=%b (esperado 0x0F0000, 0)", err, uncorrectable);

        // --- Caso 4: w(s)>3, found_syn=0, w(q)>3, found_q=1 ---
        w_q = 4'd5; found_q = 1'b1; idx_q = 4'd3; res_q = 12'h005;
        // u_idx_q para idx=3 -> 12'b1 << (11-3) = 12'b1 << 8 = 12'h100
        #10;
        if (err === 24'h005100 && uncorrectable === 1'b0)
            $display("Caso4 OK: err=0x%06h uncorrectable=%b", err, uncorrectable);
        else
            $display("Caso4 FALLO: err=0x%06h uncorrectable=%b (esperado 0x005100, 0)", err, uncorrectable);

        // --- Caso 5: ninguna condicion se cumple -> no corregible ---
        w_syn = 4'd10; found_syn = 1'b0;
        w_q = 4'd10; found_q = 1'b0;
        #10;
        if (uncorrectable === 1'b1)
            $display("Caso5 OK: uncorrectable=%b", uncorrectable);
        else
            $display("Caso5 FALLO: uncorrectable=%b (esperado 1)", uncorrectable);

        $finish;
    end

endmodule