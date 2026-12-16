# Dados de teste do protótipo

> 📌 **Transparência:** todos os dados são **fictícios**. A Viagens Ipê é uma agência fictícia, e a Aérea Jacarandá (código JC) é uma companhia fictícia. Nomes de passageiros, localizadores, voos, preços e datas são simulados.

Esta é a fonte única dos dados que os cards usam. Cada card diz quais linhas acrescenta em `prototipo/dados.js`. Nenhum card inventa dado fora desta lista.

## Constantes

| Nome | Valor |
|---|---|
| Agora simulado | 15/01/2027, 10:00 (horário de Brasília) |
| Emissão de todos os bilhetes | 10/12/2026 |
| Fim da validade dos bilhetes | 10/12/2027 |
| Rota | GRU → SSA (ida) e SSA → GRU (volta) |

## Pedidos

Preço pago = por passageiro e por trecho. Todos com um passageiro, salvo quando a tabela diz outra coisa.

| Localizador | Situação | Tarifa | Trecho e voo atual | Preço pago | Passageiros | Card |
|---|---|---|---|---|---|---|
| ABC123 | Emitido | Clássica | Ida JC 1001 · 20/01/2027 08:00 | R$ 500,00 | Ana Simulada | C01 |
| BCD234 | Emitido | Flex | Ida JC 1011 · 17/01/2027 10:00 | R$ 600,00 | Bia Simulada | C01 |
| CDE345 | Emitido | Clássica | Ida JC 1013 · 17/01/2027 09:59 | R$ 500,00 | Caio Simulado | C01 |
| DEF456 | Emitido | Promocional | Ida JC 1015 · 25/01/2027 14:00 | R$ 300,00 | Davi Simulado | C01 |
| FGH678 | Alterado pela companhia | Clássica | Ida JC 1005 · 30/01/2027 21:00 (era JC 1003 · 30/01/2027 16:00) | R$ 500,00 | Eva Simulada | C01 |
| GHI789 | Cancelado | Clássica | Ida JC 1017 · 02/02/2027 11:00 | R$ 500,00 | Gil Simulado | C01 |
| HIJ890 | Emitido | Promocional | Ida JC 1021 · 15/01/2027 18:00 | R$ 300,00 | Hugo Simulado | C01 |
| IJK901 | Cancelado pela companhia | Flex | Ida JC 1007 · 05/02/2027 09:00 | R$ 600,00 | Iris Simulada | C01 |
| JKL012 | Alterado pela companhia | Clássica | Ida JC 1023 · 16/01/2027 20:00 | R$ 500,00 | João Simulado | C01 |
| MNO345 | Emitido | Clássica | Ida JC 1025 · 22/01/2027 10:00 | R$ 500,00 | 2: Mia Simulada e Noé Simulado | C06 |
| PQR678 | Emitido | Flex | Ida JC 1027 · 22/01/2027 08:00, chega 10:30 · Volta JC 3001 · 29/01/2027 18:00 | R$ 500,00 por trecho | Pedro Simulado | C07 |
| QRS789 | Alterado pela companhia | Promocional | Ida JC 1019 · 03/02/2027 12:00 (era JC 1009 · 03/02/2027 07:00) | R$ 300,00 | Rui Simulado | C08 |
| STU901 | Emitido | Clássica | Ida JC 1029 · 23/01/2027 10:00 | R$ 500,00 | 2: Sara Simulada (bilhete emitido) e Teo Simulado (**bilhete cancelado**) | C06 |

## Voos disponíveis para remarcação voluntária

| Voo | Trecho | Partida | Chegada | Preço | Lugares | Observação | Card |
|---|---|---|---|---|---|---|---|
| JC 2107 | GRU → SSA | 17/01/2027 09:00 | 11:30 | R$ 500,00 | 5 | Parte antes de agora + 48 h: não pode aparecer | C03 |
| JC 2109 | GRU → SSA | 17/01/2027 15:00 | 17:30 | R$ 700,00 | 5 | | C03 |
| JC 2101 | GRU → SSA | 25/01/2027 07:00 | 09:30 | R$ 450,00 | 10 | | C03 |
| JC 2103 | GRU → SSA | 25/01/2027 13:00 | 15:30 | R$ 620,00 | 0 | Lotado: não pode aparecer | C03 |
| JC 2115 | GRU → SSA | 25/01/2027 16:00 | 18:30 | R$ 500,00 | 2 | **Lota na confirmação** (simula a RN-016) | C03 |
| JC 2105 | GRU → SSA | 25/01/2027 19:00 | 21:30 | R$ 500,00 | 3 | | C03 |
| JC 2111 | GRU → SSA | 25/01/2027 22:00 | 00:30 do dia 26 | R$ 480,00 | 1 | | C03 |
| JC 2117 | GRU → SSA | 27/01/2027 08:00 | 10:30 | **sem preço** | 4 | Simula a RN-031 | C04 |
| JC 2119 | GRU → SSA | 29/01/2027 15:30 | 18:00 | R$ 500,00 | 5 | Chega na mesma hora em que a volta do PQR678 parte | C07 |
| JC 2113 | GRU → SSA | 30/01/2027 08:00 | 10:30 | R$ 500,00 | 5 | | C07 |
| JC 3101 | SSA → GRU | 31/01/2027 18:00 | 20:30 | R$ 550,00 | 5 | | C07 |

Em 26/01/2027 não há voos.

## Opções da companhia (remarcação involuntária)

| Pedido | Voo proposto pela companhia | Alternativas | Card |
|---|---|---|---|
| FGH678 | JC 1005 · 30/01/2027 21:00 (o voo alterado) | JC 2121 · 31/01/2027 16:00 (4 lugares) · JC 2123 · 01/02/2027 16:00 (2 lugares; **lota na confirmação**, simula a RN-033) · JC 2125 · 31/01/2027 10:00 (0 lugares: não pode aparecer) | C08 |
| IJK901 | JC 2131 · 06/02/2027 09:00 | JC 2133 · 07/02/2027 09:00 (3 lugares) | C08 |
| QRS789 | JC 1019 · 03/02/2027 12:00 (o voo alterado) | JC 2141 · 04/02/2027 07:00 (5 lugares) | C08 |

## Formato na tela

| Dado | Formato | Exemplo |
|---|---|---|
| Valor | R$ com 2 casas e vírgula | R$ 150,00 |
| Data e hora | dd/mm/aaaa hh:mm | 25/01/2027 07:00 |
| Voo | código · data hora | JC 2101 · 25/01/2027 07:00 |
