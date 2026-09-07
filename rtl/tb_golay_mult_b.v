`timescale 1ns/1ps

module tb_golay_mult_b;

    reg  [11:0] vec;
    wire [11:0] paso1;
    wire [11:0] paso2;

    golay_mult_b u_mult1 (
        .i_vec(vec),
        .o_vec(paso1)
    );

    golay_mult_b u_mult2 (
        .i_vec(paso1),
        .o_vec(paso2)
    );

    integer i;
    integer errores;

    initial begin
        errores = 0;

        for (i = 0; i < 4096; i = i + 1) begin
            vec = i[11:0];
            #1; // dejar propagar la logica combinacional

            if (paso2 !== vec) begin
                errores = errores + 1;
                if (errores <= 10)
                    $display("FALLO vec=0x%03h: mult_b(mult_b(vec))=0x%03h (esperado 0x%03h)",
                               vec, paso2, vec);
            end
        end

        if (errores == 0)
            $display("TEST B^2=I OK: los 4096 vectores recuperan la entrada tras aplicar mult_b dos veces.");
        else
            $display("TEST B^2=I FALLO: %0d de 4096 vectores no coincidieron.", errores);

        $finish;
    end

endmodule