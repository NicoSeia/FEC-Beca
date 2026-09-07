`timescale 1ns/1ps

module tb_popcount12;

    reg  [11:0] vec;
    wire [3:0]  weight;

    popcount12 dut (
        .i_vec(vec),
        .o_weight(weight)
    );

    initial begin
        vec = 12'h000; #10;
        $display("vec=0x%03h peso=%0d (esperado 0)", vec, weight);

        vec = 12'hFFF; #10;
        $display("vec=0x%03h peso=%0d (esperado 12)", vec, weight);

        vec = 12'h001; #10;
        $display("vec=0x%03h peso=%0d (esperado 1)", vec, weight);

        // m=0xA5C = 101001011100 -> 6 unos (coincide con las 6 filas de G
        // que sumamos a mano: indices 0,2,5,7,8,9)
        vec = 12'hA5C; #10;
        $display("vec=0x%03h peso=%0d (esperado 6)", vec, weight);

        $finish;
    end

endmodule