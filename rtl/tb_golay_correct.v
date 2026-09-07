`timescale 1ns/1ps

module tb_golay_correct;

    reg  [23:0] rx, err;
    wire [23:0] cw;
    wire [11:0] msg;
    wire        corrected;

    golay_correct dut (
        .i_rx(rx),
        .i_err(err),
        .o_cw(cw),
        .o_msg(msg),
        .o_corrected(corrected)
    );

    initial begin
        // Test 1: sin error -> corrected debe ser 0
        rx  = 24'hA5C9A5; // codeword valido (m=0xA5C)
        err = 24'h000000;
        #10;
        if (cw === rx && msg === 12'hA5C && corrected === 1'b0)
            $display("TEST 1 OK: sin error, msg=0x%03h corrected=%b", msg, corrected);
        else
            $display("TEST 1 FALLO: cw=0x%06h msg=0x%03h corrected=%b", cw, msg, corrected);

        // Test 2: aplicar el error de r1 (ya conocido: Caso 2)
        rx  = 24'hA5D9A6;
        err = 24'h001003;
        #10;
        if (cw === 24'hA5C9A5 && msg === 12'hA5C && corrected === 1'b1)
            $display("TEST 2 OK: r1 corregido, cw=0x%06h msg=0x%03h corrected=%b", cw, msg, corrected);
        else
            $display("TEST 2 FALLO: cw=0x%06h msg=0x%03h corrected=%b", cw, msg, corrected);

        $finish;
    end

endmodule