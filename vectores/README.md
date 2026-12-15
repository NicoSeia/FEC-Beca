# Vectores de prueba - RS(44,28) de QR 2-M (TP3, Ej 8)

Generados por `vectores.py` (semilla fija 2026). Cada archivo `.hex` tiene una línea por caso;
la línea i de todos los archivos corresponde al mismo caso i (ver `casos.txt`).
Formato de cada línea: valor del bus en hexadecimal, ancho fijo ceil(ancho/4) dígitos, sin `0x`,
MSB primero (se lee con `$readmemh`).

Convenciones (consigna): símbolo de grado i de una palabra en bits [8i+7:8i]; primer byte de datos
en i_msg[223:216]; S_j en o_syn[8j+7:8j]; coeficiente de grado i de lambda / omega en [8i+7:8i].
Síndromes S_j = r(alfa^j), j = 0..15 (primera raíz alfa^0), GF(2^8) con p(x) = 0x11D.

| Archivo | Ancho | Módulo | Contenido |
|---|---|---|---|
| i_msg.hex | 224 | rs_encoder (entrada) | mensaje |
| o_cw.hex | 352 | rs_encoder (salida) | palabra codificada |
| e_inj.hex | 352 | (documentación) | patrón de error inyectado |
| i_rx.hex | 352 | syndrome_calc, rs_decoder (entrada) | palabra recibida = o_cw XOR e_inj |
| o_syn.hex | 128 | syndrome_calc (salida), key_equation_solver (i_syn) | síndromes |
| o_lambda.hex | 72 | key_equation_solver (salida), chien_forney (i_lambda) | localizador del riBM (beta*sigma, 9 coef.) |
| o_omega.hex | 64 | key_equation_solver (salida), chien_forney (i_omega) | evaluador Omega^(h) del riBM (8 coef.) |
| sigma_bm.hex | 72 | (referencia Ej 12) | sigma de Berlekamp-Massey normalizado (sigma_0 = 1) |
| z0_bm.hex | 64 | (referencia Ej 12) | evaluador Z0 = sigma*S mod X^16 normalizado |
| o_err.hex | 352 | chien_forney, rs_decoder (salida) | patrón de error calculado (0 si no corregible) |
| o_fail.hex | 1 | chien_forney (salida) | 1 si #raíces en las 44 posiciones != grado(lambda) |
| o_msg.hex | 224 | rs_decoder (salida) | mensaje corregido (0 si no corregible) |
| o_corrected.hex | 1 | rs_decoder (salida) | 1 si se corrigió al menos un error |
| o_uncorrectable.hex | 1 | rs_decoder (salida) | 1 si el patrón no es corregible |

Notas:
- o_lambda / o_omega son las salidas bit-exactas del riBM de Sarwate y Shanbhag (sec. IV). Si el KES
  entregado no coincide, comparar lambda/lambda_0 con sigma_bm para identificar la arquitectura.
- Cuando o_uncorrectable = 1, la consigna dice que o_msg y o_err no son válidas: el testbench no
  debe compararlas en esos casos.
- Con más de 8 errores, e_inj y o_err pueden diferir (el decodificador no puede recuperar la palabra).

## Casos (129, semilla 2026)

| Casos | Cantidad | Para qué |
|---|---|---|
| Vector del Ej 6 (mensaje 00..1B), sin errores | 1 | referencia de la consigna |
| Sin errores, mensajes aleatorios | 4 | síndromes nulos, lambda = 1 |
| 1 a 8 errores aleatorios | 10 por cada nu (80) | todos los grados del localizador |
| Errores en las posiciones 0, 15, 16, 43 | 1 | bordes de la palabra y límite paridad/datos |
| 8 errores en la paridad / 8 en los datos | 2 | bordes de región |
| Ráfaga de 8 errores en las posiciones 36..43 | 1 | errores consecutivos |
| 9 a 12 errores | 10 por cada nu (40) | patrones no corregibles |

## Cómo se calculan las salidas esperadas

Modelan el hardware, no un decodificador ideal:
- o_syn: S_j = r(alfa^j) (`rs.syndromes`).
- o_lambda, o_omega: riBM (`rs.kes_ribm`), igual que el KES de hardware.
- o_fail: búsqueda de Chien sobre lambda del riBM en las 44 posiciones; fail si la cantidad de raíces
  difiere del grado de lambda (definición de la consigna).
- o_err: Forney con Omega^(h), ecuación (12) del artículo con primera raíz alfa^0 (`rs.forney_ribm`).
- o_msg: los 28 símbolos altos de i_rx XOR o_err.
- o_corrected: 1 si no falló y o_err no es nulo.

## Uso en un testbench (ejemplo)

```verilog
localparam N_CASOS = 129;
reg [351:0] mem_rx  [0:N_CASOS-1];
reg [127:0] mem_syn [0:N_CASOS-1];
initial begin
    $readmemh("vectores/i_rx.hex",  mem_rx);
    $readmemh("vectores/o_syn.hex", mem_syn);
end
```