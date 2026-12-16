# C08 · Escolher o voo novo, sem custo, quando a companhia altera ou cancela o voo

| Versão | Dona | Situação | Bloqueado por | SpecGuard |
|---|---|---|---|---|
| v1 | Letícia Santana (Analista de Requisitos) | Rascunho para aprovação | C01, C02 | Pronta · 100 · 10 de 10 (rodada 2) |

> 📌 Cenário, empresa, pessoas e datas **simulados**.

## Contexto

Quando a companhia altera ou cancela o voo, o cliente tem direito a um voo novo sem custo ou ao valor de volta. As companhias já mostram essas opções nos canais próprios, mas quem comprou numa agência é atendido pela agência. Este card leva essas opções para "Minhas viagens". Fontes: [conversa com o negócio](../../01-negocio/conversa-com-o-negocio.md), [regras de negócio](../../02-regras/regras-de-negocio.md) (seção 5) e [dados de teste](../dados-de-teste.md).

## Objetivo

O cliente clica em "Ver opções", aceita o voo proposto pela companhia ou escolhe outro, e confirma sem pagar nada. Se preferir o valor de volta, é encaminhado ao atendimento.

## Regras

| Código | Resumo |
|---|---|
| RN-017 | Alterado pela companhia: direito a remarcar sem taxa e sem diferença, mantendo origem e destino, ou a receber o valor de volta. |
| RN-021 | Cancelado pela companhia: as mesmas opções. |
| RN-023 | Na involuntária, a tarifa não importa: até a Promocional tem direito. |
| RN-025 | Com 48 horas ou mais: "Ver opções" mostra o voo proposto, com "Aceitar este voo", e as alternativas. |
| RN-026 | Outro voo: mesma origem e destino, dentro da validade, sem taxa e sem diferença, sem limite de trocas. |
| RN-027 | Antes de confirmar: "Depois de confirmar, a troca não pode ser desfeita." Depois: pedido Emitido, voo novo, mesmo localizador e histórico. |
| RN-033 | Opção que lota antes da confirmação: "Esta opção acabou de lotar. Escolha outra.", volta para as opções e nada é trocado. |
| RN-028 | "Quero cancelar e receber o valor" leva ao atendimento: M5 (alterado) ou M6 (cancelado). |

Textos dos motivos M5 e M6: tabela "Motivos" das regras de negócio.

## Requisitos não funcionais

| Código | Meta |
|---|---|
| RNF-01 | Desempenho: cada tela aparece em até 1 segundo com os dados de teste, depois do clique. |
| RNF-02 | Segurança: 0 envios de dados para fora da página, nada gravado no navegador, só dados fictícios. |
| RNF-03 | Acessibilidade: WCAG 2.2, nível AA. |

## Critérios de aceite

```gherkin
# language: pt
Funcionalidade: Voo alterado ou cancelado pela companhia

  Contexto:
    Dado que o agora simulado é 15/01/2027 às 10:00
    E que o cliente abriu "Minhas viagens"

  Cenário: Ver as opções
    Quando o cliente clica em "Ver opções" no pedido FGH678
    Então a tela mostra o voo original JC 1003 · 30/01/2027 16:00
    E mostra o voo proposto JC 1005 · 30/01/2027 21:00, com o botão "Aceitar este voo"
    E mostra as alternativas JC 2121 · 31/01/2027 16:00 e JC 2123 · 01/02/2027 16:00
    E não mostra o JC 2125, que não tem lugar

  Cenário: Aceitar o voo proposto
    Dado a tela de opções do pedido FGH678
    Quando o cliente clica em "Aceitar este voo"
    Então a tela mostra "Depois de confirmar, a troca não pode ser desfeita."
    Quando o cliente clica em "Confirmar"
    Então o pedido FGH678 fica Emitido, com o voo JC 1005 · 30/01/2027 21:00 e o localizador FGH678
    E nenhum valor é cobrado

  Cenário: Escolher outro voo
    Dado a tela de opções do pedido FGH678
    Quando o cliente escolhe o JC 2121 · 31/01/2027 16:00 e confirma
    Então o pedido FGH678 fica Emitido, com o voo JC 2121 · 31/01/2027 16:00
    E o histórico mostra "15/01/2027 10:00 · Ida · JC 1005 · 30/01/2027 21:00 → JC 2121 · 31/01/2027 16:00 · R$ 0,00 · alteração da companhia"

  Cenário: Erro: a opção lotou antes da confirmação
    Dado a tela de opções do pedido FGH678
    Quando o cliente escolhe o JC 2123 · 01/02/2027 16:00 e confirma
    Então a tela mostra "Esta opção acabou de lotar. Escolha outra."
    E volta para as opções, sem o JC 2123
    E o pedido FGH678 continua com o voo JC 1005 · 30/01/2027 21:00

  Cenário: Voo cancelado pela companhia
    Quando o cliente clica em "Ver opções" no pedido IJK901
    Então a tela mostra o voo proposto JC 2131 · 06/02/2027 09:00 e a alternativa JC 2133 · 07/02/2027 09:00

  Cenário: Borda: tarifa Promocional também tem direito
    Quando o cliente clica em "Ver opções" no pedido QRS789, tarifa Promocional
    Então a tela mostra o voo proposto JC 1019 · 03/02/2027 12:00 e a alternativa JC 2141 · 04/02/2027 07:00

  Cenário: Quer o valor de volta, voo alterado
    Dado a tela de opções do pedido FGH678
    Quando o cliente clica em "Quero cancelar e receber o valor"
    Então a tela mostra o resumo "Localizador: FGH678 · Trecho: ida GRU → SSA · Motivo: Vamos cuidar do seu reembolso ou crédito pelo atendimento."

  Cenário: Quer o valor de volta, voo cancelado
    Dado a tela de opções do pedido IJK901
    Quando o cliente clica em "Quero cancelar e receber o valor"
    Então o resumo mostra o motivo M6, com o texto "Vamos cuidar do seu reembolso ou crédito pelo atendimento."
```

## Fora do escopo

- Reembolso e crédito de verdade (atendimento, RN-022).
- O caso com menos de 48 horas: já entregue no C01 (motivo M7, sem "Ver opções").
- Pedir mais alternativas à companhia: o protótipo usa só as opções dos dados de teste.
- Alteração pequena da companhia (RN-024): o pedido já chega como Emitido nos dados.

## Dependências

- **Bloqueado por:** C01 (botão "Ver opções") e C02 (tela de resumo para o atendimento).
- **Já existe:** a lista "Minhas viagens" com o botão "Ver opções" (C01) e o resumo para o atendimento (C02). Se o C05 já estiver pronto, o histórico do pedido é reaproveitado; se não, este card cria o histórico.
- **Dados:** acrescentar em `dados.js` o pedido QRS789, o voo original do FGH678 e as opções da companhia de FGH678 (com o JC 2123 marcado para lotar na confirmação), IJK901 e QRS789, conforme [dados de teste](../dados-de-teste.md).

## Tarefas por frente

Cada linha vira uma subtarefa, filha desta história. Valem os Padrões do protótipo do [épico](../epico.md) (PP-1 a PP-7).

| Subtarefa | Quem pega |
|---|---|
| [Dados] Acrescentar o pedido QRS789 e as opções da companhia de FGH678, IJK901 e QRS789 | Agente |
| [Regras] Criar em `regras.js` as funções que listam as opções (voo proposto e alternativas com lugar) e confirmam a troca sem custo, com um teste por cenário | Agente |
| [Tela] Ligar o botão "Ver opções" à tela de opções, com o aviso de troca definitiva e o link "Quero cancelar e receber o valor" | Agente |
| [Conferência] Conferir os eixos Card e Padrões e registrar os desvios | Analista |

## Definição de pronto

- [ ] As 4 subtarefas concluídas
- [ ] Os 8 cenários conferidos na tela
- [ ] `node --test` sem falhas, incluindo os testes dos cards anteriores
- [ ] Desvios, se houver, registrados na tabela "card × entrega × desvio"

---

# Subtarefas de C08

## [Dados] Opções da companhia
**O que fazer:** acrescentar em `dados.js` o pedido QRS789, o voo original de FGH678 (JC 1003) e a tabela "Opções da companhia", com o JC 2123 marcado para lotar na confirmação.
**Regras:** RN-017, RN-021, RN-023
**Cenários que ela prova:** dá a base dos 8 cenários de C08
**Padrões:** PP-1, PP-6, PP-7
**Pronto quando:** os dados batem com os dados de teste.

## [Regras] Opções e troca sem custo
**O que fazer:** criar a função que devolve o voo proposto e as alternativas com lugar de um pedido alterado ou cancelado, e a função que confirma a troca: pedido Emitido, voo novo, mesmo localizador, total R$ 0,00 e linha no histórico marcada "alteração da companhia".
**Regras:** RN-023, RN-025, RN-026, RN-027, RN-033
**Cenários que ela prova:** os cenários de ver, aceitar, escolher, opção lotada, cancelado e Promocional
**Padrões:** PP-3, PP-4, PP-7
**Pronto quando:** `node --test` roda os testes novos e todos os anteriores, sem falhas.

## [Tela] Tela de opções
**O que fazer:** fazer "Ver opções" abrir a tela com o voo original, o voo proposto e o botão "Aceitar este voo", a lista de alternativas, o aviso "Depois de confirmar, a troca não pode ser desfeita.", a mensagem de opção lotada, o botão "Confirmar" e o link "Quero cancelar e receber o valor", que abre o resumo do C02 com M5 ou M6.
**Regras:** RN-025, RN-027, RN-028
**Cenários que ela prova:** os 8 cenários de C08, na tela
**Padrões:** PP-2, PP-5, PP-7
**Pronto quando:** dá para aceitar, escolher e confirmar só com o teclado, e nenhuma tela de C08 mostra valor a pagar.

## [Conferência] Conferir a entrega de C08
**Eixo Card:**
1. Seguir os 8 cenários na tela, recarregando a página entre um e outro.
2. Rodar `node --test` na pasta `prototipo`.

**Eixo Padrões:**
1. Conferir que nenhuma tela de C08 cobra taxa ou diferença (RN-017).
2. PP-7: a remarcação voluntária continua funcionando igual.

**Pronto quando:** cada cenário e cada padrão tem "passou" ou um desvio registrado.
