# Etapa 2 · Regras, exceções e dependências

Versão: rascunho 0.5 · Data: 16/12/2026 · Dona das regras: Letícia Santana (Analista de Requisitos)

> 📌 **Transparência:** a Viagens Ipê é uma agência de viagens **fictícia**, e a política abaixo é a política dela, criada para o case. Valores e datas são simulados. A política foi escrita de forma coerente com a Resolução nº 400/2016 da ANAC (Agência Nacional de Aviação Civil) e com a prática das companhias aéreas brasileiras (ver Fontes oficiais).

> **Como ler.** Cada regra tem um código (`RN-001`) que nunca muda nem é reaproveitado. Regra que muda não é apagada: ganha a marca "Substituída" ou "Removida". **[validar]** = ainda é proposta.

---

## Glossário

| Termo | Significado |
|---|---|
| Pedido | Uma compra de passagem na Viagens Ipê. Tem um localizador, um ou mais passageiros e um ou dois trechos. |
| Localizador | Código de 6 letras que identifica o pedido. |
| Trecho | Um voo do pedido: **ida** ou **volta**. |
| Bilhete | A passagem emitida pela companhia aérea. Vale **1 ano a partir da emissão**. |
| Remarcação voluntária | O cliente quer mudar a data ou o horário. Depende da tarifa e pode ter taxa e diferença tarifária. |
| Remarcação involuntária | A companhia alterou ou cancelou o voo. Não tem taxa nem diferença tarifária. |
| Autosserviço | O cliente resolve sozinho, na área "Minhas viagens". |
| Tarifa | Tipo de passagem comprada: **Promocional**, **Clássica** ou **Flex**. |
| Taxa de remarcação | Valor fixo cobrado por passageiro e por trecho remarcado. |
| Diferença tarifária | Quanto o voo novo custa a mais que o voo pago. |
| Motivo de atendimento | Código que diz por que o caso foi para uma pessoa. |
| Agora simulado | Data e hora fixas que o protótipo usa como "agora": **15/01/2027, 10:00, horário de Brasília**. |

## Situações de um pedido

| Situação | Quando |
|---|---|
| Emitido | Bilhete emitido; o cliente ainda não voou o trecho. |
| Em emissão | Compra feita; a companhia ainda não emitiu. |
| Voado | O embarque do trecho já passou. |
| Cancelado | O pedido foi cancelado. |
| Alterado pela companhia | A companhia mudou a data ou o horário do voo. |
| Cancelado pela companhia | A companhia cancelou o voo depois da emissão. |

Na lista de "Minhas viagens", o pedido alterado mostra "Seu voo foi alterado pela companhia." e o cancelado mostra "Seu voo foi cancelado pela companhia."

---

## 1. Remarcação voluntária: quem pode

| Código | Regra |
|---|---|
| RN-001 | Só pode ser remarcado o trecho de um pedido **Emitido**. Se o pedido estiver em outra situação, o botão "Remarcar" não aparece e a tela mostra a situação. Exceção: **Alterado pela companhia** e **Cancelado pela companhia** seguem a seção 5. |
| RN-002 | O autosserviço aceita remarcação voluntária quando faltam **48 horas ou mais** para o embarque do trecho. Com menos de 48 horas, o caso vai para o atendimento com o motivo **M1**. *(SLA de segurança da agência: falar com a companhia pode levar tempo, por telefone ou chat.)* |
| RN-003 | A tarifa diz se o bilhete é **elegível à remarcação voluntária**. **Promocional:** não é elegível, nem pagando taxa, nem pelo atendimento; a tela mostra "Sua tarifa não permite remarcação". **Clássica** e **Flex:** são elegíveis, com os valores da seção 3. |
| RN-004 | **Removida em 16/12/2026.** Não há limite de remarcações voluntárias. |
| RN-020 | Quando mais de uma regra impede a remarcação, vale a primeira desta ordem: (1) situação do pedido, RN-001; (2) passageiro com bilhete cancelado, RN-032; (3) tarifa Promocional, RN-003; (4) prazo, RN-002. A tela mostra só esse motivo. |

## 2. Escolher o voo novo

| Código | Regra |
|---|---|
| RN-005 | A remarcação mantém origem e destino. Para mudar um dos dois, o caso vai para o atendimento com o motivo **M2**. |
| RN-006 | Em pedido de ida e volta, o cliente escolhe remarcar a ida, a volta ou as duas. A chegada da ida precisa ser **antes** da partida da volta. Se não for (inclusive no mesmo horário), a tela mostra "A ida precisa chegar antes da volta" e não deixa seguir. |
| RN-007 | A nova data vai de **48 horas depois do agora** até o **fim da validade do bilhete** (1 ano a partir da emissão), **incluindo o último dia**. Datas fora dessa faixa não podem ser escolhidas. Substitui "até 180 dias depois da data original". |
| RN-008 | Todos os passageiros do pedido remarcam juntos. Para remarcar só parte deles, o caso vai para o atendimento com o motivo **M4**. |
| RN-009 | A lista mostra só voos com assentos para **todos** os passageiros do pedido. Sem voo na data, a tela mostra "Não há voos com lugar para todos nesta data". |
| RN-030 | O pedido de mudança de origem ou destino (M2) só aparece em pedidos que podem ser remarcados pelo autosserviço (RN-001 a RN-003). |
| RN-032 | Se algum passageiro do pedido tiver o bilhete cancelado, o pedido não é remarcado pelo autosserviço: vai para o atendimento com o motivo **M8**. |

## 3. Valores da remarcação voluntária

| Código | Regra |
|---|---|
| RN-010 | Taxa de remarcação por passageiro e por trecho: **Clássica R$ 150,00** · **Flex R$ 0,00**. *(valores fictícios)* |
| RN-011 | Diferença tarifária por passageiro e por trecho = preço do voo novo − preço pago. Se o resultado for negativo, a diferença é **R$ 0,00** e **não há devolução**; a tela avisa isso no resumo, antes de confirmar. |
| RN-012 | Total = soma das taxas + soma das diferenças. Valores em reais, com 2 casas decimais. |
| RN-031 | Se o voo novo não tiver preço informado, a tela não calcula e mostra "Não foi possível calcular. Fale com o atendimento." |

## 4. Confirmar

| Código | Regra |
|---|---|
| RN-013 | Antes de confirmar, a tela mostra o resumo: voo atual, voo novo, taxa, diferença, total e, quando houver, o aviso de não devolução. O botão "Confirmar" só funciona com a caixa "Li e concordo com a política de remarcação" marcada. Sem a caixa, a tela mostra "Marque a caixa para confirmar." |
| RN-014 | Se o total for maior que zero, o pagamento é feito com o cartão salvo (no protótipo, **pagamento simulado, sempre aprovado**). Se o total for zero, a remarcação é confirmada sem pagamento. |
| RN-015 | Depois de confirmar: o pedido mostra o voo novo, **mantém o localizador** e registra a remarcação no histórico (data, trecho, voo antigo, voo novo e total). |
| RN-016 | Se o voo escolhido ficar sem lugar entre a escolha e a confirmação, a tela mostra "Este voo acabou de lotar. Escolha outro" e volta para a lista de voos. Nada é cobrado. |

## 5. Remarcação involuntária: a companhia mudou o voo

| Código | Regra |
|---|---|
| RN-017 | Pedido **Alterado pela companhia**, quando o horário de partida ou de chegada mudou **mais de 30 minutos** (voo doméstico) ou **mais de 1 hora** (voo internacional), ou quando o aviso chegou com **menos de 72 horas** do voo: o cliente tem direito a escolher entre **remarcar sem taxa e sem diferença tarifária**, mantendo origem e destino, ou **receber o valor de volta** (RN-022). No autosserviço, segue a RN-025. |
| RN-021 | Pedido **Cancelado pela companhia**: o cliente tem as mesmas opções da RN-017. No autosserviço, segue a RN-025. |
| RN-022 | Na devolução, o cliente escolhe entre **reembolso integral** e **crédito** para uma nova compra. O crédito é uma opção a mais: nunca substitui o reembolso. |
| RN-023 | Na remarcação involuntária, a tarifa (RN-003) não importa: até a tarifa Promocional tem direito. Substitui "não valem o prazo de 48 horas nem a regra da tarifa". |
| RN-024 | Alteração da companhia de até 30 minutos (doméstico) ou até 1 hora (internacional), avisada com 72 horas ou mais, não dá direito à remarcação involuntária: o pedido segue como **Emitido**, com o horário novo. |
| RN-025 | Com **48 horas ou mais** até o embarque, o pedido alterado ou cancelado pela companhia mostra o botão **"Ver opções"**. A tela de opções traz o **voo proposto** pela companhia, com o botão "Aceitar este voo", e a opção de **escolher outro voo** disponível. |
| RN-026 | O outro voo mantém origem e destino e fica dentro da validade do bilhete. A troca é **sem taxa e sem diferença tarifária**, e não há limite de trocas por alteração da companhia. |
| RN-027 | Antes de confirmar, a tela avisa: "Depois de confirmar, a troca não pode ser desfeita." Depois de confirmar, o pedido volta a ser **Emitido**, com o voo novo e o mesmo localizador, e a troca fica no histórico. |
| RN-028 | Na tela de opções, "Quero cancelar e receber o valor" leva ao atendimento com o motivo **M5** (alterado) ou **M6** (cancelado), por causa da RN-022. |
| RN-033 | Se a opção escolhida ficar sem lugar antes da confirmação, a tela mostra "Esta opção acabou de lotar. Escolha outra." e volta para as opções, sem trocar nada. |
| RN-029 | Com **menos de 48 horas** até o embarque, o autosserviço não mostra opções: a tela orienta a falar direto com a companhia aérea (**M7**). *(SLA de segurança da agência.)* |

**Decisão de 16/12/2026 (revista):** o cliente escolhe sozinho o voo novo, como já fazem as companhias nos canais próprios. A devolução (reembolso ou crédito) fica com o atendimento. O protótipo simula as alternativas da companhia.

## 6. Exceções: quando o caso vai para uma pessoa

| Código | Regra |
|---|---|
| RN-018 | Quando o caso vai para o atendimento, a tela mostra o texto do motivo (tabela abaixo) e um resumo pronto (localizador, trecho e motivo). No protótipo, o resumo só aparece na tela: nada é enviado. |

| Motivo | Quando | Regra | Texto na tela |
|---|---|---|---|
| M1 | Menos de 48 horas para o embarque | RN-002 | "Faltam menos de 48 horas para o embarque." |
| M2 | Quer mudar origem ou destino | RN-005 | "A mudança de origem ou destino é feita pelo atendimento." |
| M3 | **Removido em 16/12/2026** (era "pedido já remarcado") | RN-004 | — |
| M4 | Quer remarcar só parte dos passageiros | RN-008 | "A remarcação de parte dos passageiros é feita pelo atendimento." |
| M5 | Voo alterado pela companhia, e o cliente quer cancelar e receber o valor | RN-028 | "Vamos cuidar do seu reembolso ou crédito pelo atendimento." |
| M6 | Voo cancelado pela companhia, e o cliente quer cancelar e receber o valor | RN-028 | "Vamos cuidar do seu reembolso ou crédito pelo atendimento." |
| M7 | Voo alterado ou cancelado pela companhia, com menos de 48 horas para o embarque | RN-029 | "Faltam menos de 48 horas para o embarque. Fale direto com a companhia aérea." *(quem resolve é a companhia, não o atendimento da agência)* |
| M8 | Algum passageiro do pedido tem o bilhete cancelado | RN-032 | "Um dos passageiros não pode ser remarcado. O atendimento vai ajudar." |

## 7. Dados e horário

| Código | Regra |
|---|---|
| RN-019 | Datas e horas são mostradas no horário de Brasília. O protótipo usa o **agora simulado** (15/01/2027, 10:00) em todas as contas de prazo, para que os testes deem sempre o mesmo resultado. |

## 8. Requisitos não funcionais do protótipo

| Código | Requisito |
|---|---|
| RNF-01 | **Desempenho:** cada tela aparece em até **1 segundo** com os dados de teste, depois do clique. |
| RNF-02 | **Segurança:** o protótipo faz **0 envios** de dados para fora da página, **não grava** nada no navegador e usa **só dados fictícios**. |
| RNF-03 | **Acessibilidade:** as telas atendem à **WCAG 2.2, nível AA**: tudo funciona pelo teclado, todo texto tem contraste de pelo menos 4,5:1, e nenhuma informação depende só de cor. |

## 9. Riscos aceitos para o protótipo

Decisão de Letícia Santana em 16/12/2026. No produto real, estes temas voltam a ser perguntas abertas.

| Tema | Por que o risco é aceito no protótipo |
|---|---|
| Dado pessoal (LGPD) | Todos os dados são fictícios. |
| Controle de acesso | Não há login: o protótipo mostra os pedidos de um cliente simulado. |
| Dependência de serviço externo | Companhia aérea e pagamento são simulados e sempre respondem. |
| Cartão de pagamento | Nenhum dado de cartão existe no protótipo. |

---

## Dependências

| Dependência | No produto real | No protótipo |
|---|---|---|
| Pedidos | Sistema de pedidos da Viagens Ipê | Lista de pedidos simulados num arquivo de dados |
| Voos disponíveis | Integração com a companhia aérea | Lista de voos simulados no mesmo arquivo |
| Política de tarifas | Este documento | Tabela de taxas da RN-010 |
| Pagamento | Gateway de pagamento | Simulado, sempre aprovado (RN-014) |
| Atendimento | Chat da Viagens Ipê | Resumo na tela (RN-018) |

## Fora do escopo

- Pagamento real, estorno e devolução real de valores.
- Mudar origem ou destino, nome de passageiro ou tarifa.
- Remarcação pelo aplicativo.
- Desistência da compra (direito de arrependimento).
- A devolução na remarcação involuntária (reembolso ou crédito): fica com o atendimento.

## Fontes oficiais

- ANAC, Resolução nº 400/2016, art. 12 (alteração programada pelo transportador): https://pergamum.anac.gov.br/pergamum/vinculos/RA2016-0400.pdf
- ANAC, "Alterações da viagem e reembolso": https://www.gov.br/anac/pt-br/assuntos/passageiros/anac_passageiro/alteracoes-da-viagem-e-reembolso
- W3C, WCAG 2.2: https://www.w3.org/TR/WCAG22/
- Regras de remarcação publicadas pelas companhias aéreas brasileiras, consultadas em 16/12/2026, para conferir a prática de taxa por tarifa, taxa por passageiro e por trecho, diferença tarifária e validade do bilhete. Os valores deste documento **não** são os delas.

> 💡 **Nota de estudo:** remarcação **voluntária** e **involuntária** parecem a mesma coisa na tela, mas seguem regras opostas: numa o cliente paga, na outra a companhia é que deve. Separar as duas antes de escrever o card evita que o agente aplique a taxa onde a lei diz que não cabe.
