`timescale 1ns/1ps

module tb_golay_encoder;

    reg         clk;
    reg         rst;
    reg  [11:0] msg;
    wire [23:0] cw;

    golay_encoder dut (
        .i_clk(clk),
        .i_rst(rst),
        .i_msg(msg),
        .o_cw(cw)
    );

    // generador de clock: periodo 10ns
    initial clk = 0;
    always #5 clk = ~clk;

    initial begin
        // --- inicializacion y reset ---
        rst = 1;
        msg = 12'h000;
        #12;                    // dejar pasar un par de flancos con reset activo

        // cambiamos el estimulo en negedge para evitar carreras con
        // el flanco de sampleo del DUT (que es posedge)
        @(negedge clk);
        rst = 0;
        msg = 12'hA5C;

        @(posedge clk);         // el DUT captura msg=0xA5C en este flanco
        #1;                     // pequeno delta para que o_cw se estabilice

        if (cw === 24'hA5C9A5)
            $display("TEST 1 OK: msg=0x%03h -> cw=0x%06h", msg, cw);
        else
            $display("TEST 1 FALLO: msg=0x%03h -> cw=0x%06h (esperado 0xA5C9A5)", msg, cw);

        // --- test de reset en medio de la operacion ---
        @(negedge clk);
        rst = 1;

        @(posedge clk);
        #1;

        if (cw === 24'h000000)
            $display("TEST 2 OK: reset limpia o_cw");
        else
            $display("TEST 2 FALLO: o_cw=0x%06h tras reset (esperado 0)", cw);

        $finish;
    end

endmodule