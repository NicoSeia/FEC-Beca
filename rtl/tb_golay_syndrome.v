`timescale 1ns/1ps

module tb_golay_syndrome;

    reg  [23:0] rx;
    wire [11:0] syn;

    golay_syndrome dut (
        .i_rx(rx),
        .o_syn(syn)
    );

    initial begin
        // r1 = 0xA5D9A6 -> sindrome esperado 111010101010 = 0xEAA
        // (ya lo calculamos a mano y en Python, peso 7)
        rx = 24'hA5D9A6;
        #10;
        if (syn === 12'hEAA)
            $display("TEST r1 OK: rx=0x%06h -> syn=0x%03h", rx, syn);
        else
            $display("TEST r1 FALLO: rx=0x%06h -> syn=0x%03h (esperado 0xEAA)", rx, syn);

        // codeword valido (v = 0xA5C9A5, el que generamos codificando m=0xA5C)
        // -> sindrome esperado 0 (porque v.H^T = 0 para cualquier codeword)
        rx = 24'hA5C9A5;
        #10;
        if (syn === 12'h000)
            $display("TEST codeword valido OK: rx=0x%06h -> syn=0x%03h", rx, syn);
        else
            $display("TEST codeword valido FALLO: rx=0x%06h -> syn=0x%03h (esperado 0)", rx, syn);

        $finish;
    end

endmodule