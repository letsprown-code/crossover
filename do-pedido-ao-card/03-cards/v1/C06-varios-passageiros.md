# C06 · Remarcar pedido com mais de um passageiro

| Versão | Dona | Situação | Bloqueado por | SpecGuard |
|---|---|---|---|---|
| v1 | Letícia Santana (Analista de Requisitos) | Rascunho para aprovação | C05, C02 | Pronta · 100 · 10 de 10 (rodada 3) |

> 📌 Cenário, empresa, pessoas e datas **simulados**.

## Contexto

Os cards C03 a C05 tratam um passageiro. Famílias e grupos compram vários passageiros no mesmo pedido, e todos precisam ir juntos no voo novo. Este card amplia a remarcação voluntária para pedidos de **só ida com mais de um passageiro**. Fontes: [regras de negócio](../../02-regras/regras-de-negocio.md) e [dados de teste](../dados-de-teste.md).

## Objetivo

O cliente remarca todos os passageiros juntos, vê só voos com lugar para todos e paga taxa e diferença por passageiro. Se quiser remarcar só parte deles, é encaminhado ao atendimento.

## Regras

| Código | Resumo |
|---|---|
| RN-008 | Todos os passageiros remarcam juntos. Para remarcar só parte deles: motivo M4. |
| RN-009 | Só voos com lugar para todos os passageiros do pedido. |
| RN-010 | Taxa por passageiro e por trecho. |
| RN-011 | Diferença por passageiro e por trecho; negativa vira R$ 0,00, sem devolução. |
| RN-012 | Total = soma das taxas + soma das diferenças. |
| RN-018 | Resumo para o atendimento: localizador, trecho e motivo. |
| RN-032 | Algum passageiro com o bilhete cancelado: o pedido vai para o atendimento com o motivo M8. |
| RN-020 | Na ordem dos impedimentos, o passageiro com bilhete cancelado vem logo depois da situação do pedido. |

Textos dos motivos M4 e M8: tabela "Motivos" das regras de negócio.

## Requisitos não funcionais

| Código | Meta |
|---|---|
| RNF-01 | Desempenho: cada tela aparece em até 1 segundo com os dados de teste, depois do clique. |
| RNF-02 | Segurança: 0 envios de dados para fora da página, nada gravado no navegador, só dados fictícios. |
| RNF-03 | Acessibilidade: WCAG 2.2, nível AA. |

## Critérios de aceite

```gherkin
# language: pt
Funcionalidade: Remarcar vários passageiros

  Contexto:
    Dado que o agora simulado é 15/01/2027 às 10:00
    E o pedido MNO345, tarifa Clássica, com 2 passageiros, preço pago R$ 500,00 cada

  Cenário: Só voos com lugar para todos
    Quando o cliente clica em "Remarcar" no pedido MNO345 e escolhe a data 25/01/2027
    Então a lista mostra, nesta ordem: JC 2101 às 07:00, JC 2115 às 16:00 e JC 2105 às 19:00
    E não mostra o JC 2111, que tem 1 lugar

  Cenário: Valores por passageiro, voo novo mais caro
    Quando o cliente escolhe o voo JC 2109 · 17/01/2027 15:00, de R$ 700,00
    Então a tela mostra taxa R$ 300,00 (2 × R$ 150,00), diferença R$ 400,00 (2 × R$ 200,00) e total R$ 700,00

  Cenário: Valores por passageiro, mesmo preço
    Quando o cliente escolhe o voo JC 2105 · 25/01/2027 19:00, de R$ 500,00
    Então a tela mostra taxa R$ 300,00, diferença R$ 0,00 e total R$ 300,00

  Cenário: Confirmar com todos os passageiros
    Dado o resumo de valores do pedido MNO345 com o voo JC 2105 e total R$ 300,00
    Quando o cliente marca a caixa da política e clica em "Confirmar"
    Então o pedido MNO345 mostra o voo JC 2105 · 25/01/2027 19:00 para Mia Simulada e Noé Simulado

  Cenário: Remarcar só parte dos passageiros
    Quando o cliente clica em "Quero remarcar só alguns passageiros" no pedido MNO345
    Então a tela mostra o resumo "Localizador: MNO345 · Trecho: ida GRU → SSA · Motivo: A remarcação de parte dos passageiros é feita pelo atendimento."

  Cenário: Erro: um dos passageiros tem o bilhete cancelado
    Dado o pedido STU901, com Sara Simulada (bilhete emitido) e Teo Simulado (bilhete cancelado)
    Então o pedido STU901 não mostra o botão "Remarcar"
    E mostra "Um dos passageiros não pode ser remarcado. O atendimento vai ajudar."
    E mostra o botão "Falar com o atendimento"

  Cenário: Pedido de um passageiro não mostra a opção
    Dado o pedido ABC123, com um passageiro
    Então o pedido ABC123 não mostra "Quero remarcar só alguns passageiros"
```

## Fora do escopo

- Escolher quais passageiros remarcar no autosserviço.
- Ida e volta (C07).
- Mudar as regras de um passageiro só, já entregues em C03 a C05: elas valem com a quantidade 1.

## Dependências

- **Bloqueado por:** C05 (remarcação completa de um passageiro) e C02 (tela de resumo para o atendimento).
- **Já existe:** listar voos (C03), calcular valores (C04), confirmar (C05) e o resumo para o atendimento (C02).
- **Dados:** acrescentar em `dados.js` os pedidos MNO345 e STU901, conforme [dados de teste](../dados-de-teste.md).

## Tarefas por frente

Cada linha vira uma subtarefa, filha desta história. Valem os Padrões do protótipo do [épico](../epico.md) (PP-1 a PP-7).

| Subtarefa | Quem pega |
|---|---|
| [Dados] Acrescentar os pedidos MNO345 e STU901, com 2 passageiros cada | Agente |
| [Regras] Fazer as funções de listar voos, calcular valores e confirmar considerarem a quantidade de passageiros, com um teste por cenário e sem quebrar os testes de um passageiro | Agente |
| [Tela] Mostrar os valores por passageiro, os nomes no pedido e o link "Quero remarcar só alguns passageiros" | Agente |
| [Conferência] Conferir os eixos Card e Padrões e registrar os desvios | Analista |

## Definição de pronto

- [ ] As 4 subtarefas concluídas
- [ ] Os 7 cenários conferidos na tela
- [ ] `node --test` sem falhas, incluindo os testes dos cards anteriores
- [ ] Desvios, se houver, registrados na tabela "card × entrega × desvio"

---

# Subtarefas de C06

## [Dados] Pedido com 2 passageiros
**O que fazer:** acrescentar em `dados.js` os pedidos MNO345 e STU901 da tabela de pedidos.
**Regras:** RN-008, RN-032
**Cenários que ela prova:** dá a base dos cenários de C06
**Padrões:** PP-1, PP-6, PP-7
**Pronto quando:** o pedido aparece em "Minhas viagens" com os 2 nomes.

## [Regras] Quantidade de passageiros
**O que fazer:** fazer a lista de voos exigir lugares para todos, e o cálculo multiplicar taxa e diferença pela quantidade de passageiros. A confirmação troca o voo de todos.
**Regras:** RN-008, RN-009, RN-010, RN-011, RN-012, RN-032
**Cenários que ela prova:** os 7 cenários de C06
**Padrões:** PP-4, PP-7
**Pronto quando:** `node --test` roda os testes novos e todos os anteriores, sem falhas.

## [Tela] Vários passageiros
**O que fazer:** mostrar no resumo a conta por passageiro ("2 × R$ 150,00"), os nomes no pedido, e o link "Quero remarcar só alguns passageiros" só em pedidos com mais de um passageiro, levando à tela de resumo do C02 com o motivo M4. No pedido com bilhete cancelado, mostrar o texto do motivo M8 e o botão "Falar com o atendimento".
**Regras:** RN-008, RN-018, RN-032
**Cenários que ela prova:** os 7 cenários de C06, na tela
**Padrões:** PP-2, PP-5, PP-7
**Pronto quando:** os valores e os textos aparecem iguais aos cenários.

## [Conferência] Conferir a entrega de C06
**Eixo Card:**
1. Seguir os 7 cenários na tela, recarregando a página entre um e outro.
2. Rodar `node --test` na pasta `prototipo` e ver os testes de um passageiro continuarem passando.

**Eixo Padrões:**
1. PP-7: as funções foram ampliadas, sem duplicar código para um e vários passageiros.

**Pronto quando:** cada cenário e cada padrão tem "passou" ou um desvio registrado.
