`timescale 1ns/1ps

module tb_golay_row_search;

    reg  [11:0] vec;
    wire        found;
    wire [3:0]  idx;
    wire [11:0] res;

    golay_row_search dut (
        .i_vec(vec),
        .o_found(found),
        .o_idx(idx),
        .o_res(res)
    );

    // ---- generamos las 12 filas b_i localmente, reusando golay_mult_b ya
    //      validado (TEST B^2=I), para tener una referencia independiente
    //      contra la cual comparar la salida del DUT ----
    reg  [11:0] u_i [0:11];
    wire [11:0] b_row [0:11];

    genvar gi;
    generate
        for (gi = 0; gi < 12; gi = gi + 1) begin : gen_ref_rows
            golay_mult_b u_ref_mult (
                .i_vec(u_i[gi]),
                .o_vec(b_row[gi])
            );
        end
    endgenerate

    integer k;
    initial begin
        for (k = 0; k < 12; k = k + 1)
            u_i[k] = 12'b1 << (11 - k);
    end

    function [3:0] peso;
        input [11:0] v;
        integer b;
        begin
            peso = 4'b0;
            for (b = 0; b < 12; b = b + 1)
                peso = peso + v[b];
        end
    endfunction

    integer i, j;
    integer errores;
    reg        encontrado_ref;
    reg [3:0]  idx_ref;
    reg [11:0] res_ref;

    initial begin
        #1; // dejar que u_i / b_row se establezcan
        errores = 0;

        for (i = 0; i < 4096; i = i + 1) begin
            vec = i[11:0];
            #1;

            // referencia calculada "a mano" dentro del propio testbench
            encontrado_ref = 1'b0;
            idx_ref = 4'b0;
            res_ref = 12'b0;
            for (j = 0; j < 12; j = j + 1) begin
                if (!encontrado_ref && peso(vec ^ b_row[j]) <= 4'd2) begin
                    encontrado_ref = 1'b1;
                    idx_ref = j[3:0];
                    res_ref = vec ^ b_row[j];
                end
            end

            if (found !== encontrado_ref ||
                (encontrado_ref && (idx !== idx_ref || res !== res_ref))) begin
                errores = errores + 1;
                if (errores <= 10)
                    $display("FALLO vec=0x%03h: DUT(found=%b idx=%0d res=0x%03h) vs REF(found=%b idx=%0d res=0x%03h)",
                               vec, found, idx, res, encontrado_ref, idx_ref, res_ref);
            end
        end

        if (errores == 0)
            $display("TEST golay_row_search OK: barrido exhaustivo de 4096 vectores correcto.");
        else
            $display("TEST golay_row_search FALLO: %0d de 4096 vectores incorrectos.", errores);

        $finish;
    end

endmodule