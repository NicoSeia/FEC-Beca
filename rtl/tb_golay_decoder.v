`timescale 1ns/1ps

module tb_golay_decoder;

    reg         clk;
    reg         rst;
    reg  [23:0] rx;

    wire [11:0] msg;
    wire [23:0] err;
    wire        corrected;
    wire        uncorrectable;

    golay_decoder dut (
        .i_clk(clk),
        .i_rst(rst),
        .i_rx(rx),
        .o_msg(msg),
        .o_err(err),
        .o_corrected(corrected),
        .o_uncorrectable(uncorrectable)
    );

    // generador de clock: periodo 10ns
    initial clk = 0;
    always #5 clk = ~clk;

    initial begin
        // --- reset inicial ---
        rst = 1;
        rx  = 24'h0;
        #12;
        @(negedge clk);
        rst = 0;

        // dejamos pasar 3 ciclos "vacios" para que el pipeline se estabilice
        @(posedge clk);
        @(posedge clk);
        @(posedge clk);

        // ================================================================
        // CASO r1 = 0xA5D9A6 -> esperado: Caso 2, msg=0xA5C, err=0x001003
        // ================================================================
        @(negedge clk);
        rx = 24'hA5D9A6;

        @(posedge clk);   // ciclo 1: entra a E1
        @(posedge clk);   // ciclo 2: entra a E2
        @(posedge clk);   // ciclo 3: sale por E3, resultado listo
        #1;

        if (msg === 12'hA5C && err === 24'h001003 && corrected === 1'b1 && uncorrectable === 1'b0)
            $display("r1 OK: msg=0x%03h err=0x%06h corrected=%b uncorrectable=%b",
                       msg, err, corrected, uncorrectable);
        else begin
            $display("r1 FALLO:");
            $display("  obtenido : msg=0x%03h err=0x%06h corrected=%b uncorrectable=%b",
                       msg, err, corrected, uncorrectable);
            $display("  esperado : msg=0xA5C err=0x001003 corrected=1 uncorrectable=0");
        end

        // ================================================================
        // CASO r2 = 0xA5F9A4 -> esperado: Caso 4, msg=0xA5C, err=0x003001
        // ================================================================
        @(negedge clk);
        rx = 24'hA5F9A4;

        @(posedge clk);
        @(posedge clk);
        @(posedge clk);
        #1;

        if (msg === 12'hA5C && err === 24'h003001 && corrected === 1'b1 && uncorrectable === 1'b0)
            $display("r2 OK: msg=0x%03h err=0x%06h corrected=%b uncorrectable=%b",
                       msg, err, corrected, uncorrectable);
        else begin
            $display("r2 FALLO:");
            $display("  obtenido : msg=0x%03h err=0x%06h corrected=%b uncorrectable=%b",
                       msg, err, corrected, uncorrectable);
            $display("  esperado : msg=0xA5C err=0x003001 corrected=1 uncorrectable=0");
        end

        // ================================================================
        // CASO r3 = 0xA5C9AA -> esperado: no corregible
        // (msg/err no son validas en este caso, no se comparan sus valores)
        // ================================================================
        @(negedge clk);
        rx = 24'hA5C9AA;

        @(posedge clk);
        @(posedge clk);
        @(posedge clk);
        #1;

        if (uncorrectable === 1'b1)
            $display("r3 OK: uncorrectable=%b (msg/err no validas, no se chequean)", uncorrectable);
        else
            $display("r3 FALLO: uncorrectable=%b (esperado 1)", uncorrectable);

        $finish;
    end

endmodule