`timescale 1ns/1ps

module tb_popcount12;

    reg  [11:0] vec;
    wire [3:0]  weight;

    popcount12 dut (
        .i_vec(vec),
        .o_weight(weight)
    );

    // Referencia (solo para el testbench, no es RTL sintetizable):
    // las funciones y los loops procedurales son validos aca porque
    // el testbench no se sintetiza, solo se simula.
    function [3:0] peso_esperado;
        input [11:0] v;
        integer k;
        begin
            peso_esperado = 4'b0;
            for (k = 0; k < 12; k = k + 1)
                peso_esperado = peso_esperado + v[k];
        end
    endfunction

    integer i;
    integer errores;

    initial begin
        errores = 0;

        for (i = 0; i < 4096; i = i + 1) begin
            vec = i[11:0];
            #1;

            if (weight !== peso_esperado(vec)) begin
                errores = errores + 1;
                if (errores <= 10)
                    $display("FALLO vec=0x%03h: o_weight=%0d (esperado %0d)",
                               vec, weight, peso_esperado(vec));
            end
        end

        if (errores == 0)
            $display("TEST popcount12 OK: barrido exhaustivo de 4096 vectores correcto.");
        else
            $display("TEST popcount12 FALLO: %0d de 4096 vectores incorrectos.", errores);

        $finish;
    end

endmodule