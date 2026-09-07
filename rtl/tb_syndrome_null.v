`timescale 1ns/1ps

module tb_syndrome_null;

    // Generamos las 4096 palabras codigo con golay_encoder (secuencial,
    // latencia 1 ciclo) y verificamos que golay_syndrome de cada una sea 0.

    reg         clk, rst;
    reg  [11:0] msg;
    wire [23:0] cw;

    golay_encoder u_enc (
        .i_clk(clk), .i_rst(rst),
        .i_msg(msg), .o_cw(cw)
    );

    wire [11:0] syn;
    golay_syndrome u_syn (
        .i_rx(cw),
        .o_syn(syn)
    );

    initial clk = 0;
    always #5 clk = ~clk;

    integer i;
    integer errores;

    initial begin
        rst = 1;
        msg = 12'h000;
        #12;
        @(negedge clk);
        rst = 0;

        errores = 0;

        for (i = 0; i < 4096; i = i + 1) begin
            @(negedge clk);
            msg = i[11:0];

            @(posedge clk);  // el encoder captura msg en este flanco
            #1;              // cw ya deberia estar actualizado (latencia 1 ciclo)

            if (syn !== 12'h000) begin
                errores = errores + 1;
                if (errores <= 10)
                    $display("FALLO m=0x%03h: cw=0x%06h syn=0x%03h (esperado 0)",
                               msg, cw, syn);
            end
        end

        if (errores == 0)
            $display("TEST sindrome nulo OK: las 4096 palabras codigo dan sindrome 0.");
        else
            $display("TEST sindrome nulo FALLO: %0d de 4096 palabras con sindrome no nulo.", errores);

        $finish;
    end

endmodule