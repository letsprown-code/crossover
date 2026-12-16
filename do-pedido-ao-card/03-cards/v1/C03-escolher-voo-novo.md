# C03 · Escolher uma nova data e ver os voos disponíveis

| Versão | Dona | Situação | Bloqueado por | SpecGuard |
|---|---|---|---|---|
| v1 | Letícia Santana (Analista de Requisitos) | Rascunho para aprovação | C01 | Pronta · 100 · 10 de 10 (rodada 2) |

> 📌 Cenário, empresa, pessoas e datas **simulados**.

## Contexto

Na remarcação voluntária, o cliente precisa ver quais voos existem antes de saber quanto vai pagar. Este card abre a remarcação a partir do botão "Remarcar" do C01, para pedidos com **um passageiro e só ida**. Fontes: [regras de negócio](../../02-regras/regras-de-negocio.md) e [dados de teste](../dados-de-teste.md).

## Objetivo

O cliente clica em "Remarcar", escolhe uma data e vê a lista de voos da mesma rota com lugar, em ordem de horário. Ele escolhe um voo para seguir para os valores.

## Regras

| Código | Resumo |
|---|---|
| RN-005 | Mesma origem e mesmo destino do trecho original. |
| RN-007 | A data vai de 48 horas depois do agora até o fim da validade do bilhete, incluindo o último dia (10/12/2027 nos dados de teste). |
| RN-009 | Só voos com lugar para todos os passageiros. Sem voo: "Não há voos com lugar para todos nesta data". |
| RN-019 | Agora simulado: 15/01/2027, 10:00. |

## Requisitos não funcionais

| Código | Meta |
|---|---|
| RNF-01 | Desempenho: cada tela aparece em até 1 segundo com os dados de teste, depois do clique. |
| RNF-02 | Segurança: 0 envios de dados para fora da página, nada gravado no navegador, só dados fictícios. |
| RNF-03 | Acessibilidade: WCAG 2.2, nível AA. |

## Critérios de aceite

```gherkin
# language: pt
Funcionalidade: Escolher o voo novo

  Contexto:
    Dado que o agora simulado é 15/01/2027 às 10:00
    E que o cliente clicou em "Remarcar" no pedido ABC123 (ida GRU → SSA, um passageiro)

  Cenário: Ver os voos de uma data
    Quando o cliente escolhe a data 25/01/2027
    Então a lista mostra, nesta ordem: JC 2101 às 07:00, JC 2115 às 16:00, JC 2105 às 19:00 e JC 2111 às 22:00
    E não mostra o JC 2103, que não tem lugar

  Cenário: Borda: voo que parte antes de agora + 48 horas
    Quando o cliente escolhe a data 17/01/2027
    Então a lista mostra só o JC 2109 às 15:00
    E não mostra o JC 2107 às 09:00

  Cenário: Data sem voos
    Quando o cliente escolhe a data 26/01/2027
    Então a tela mostra "Não há voos com lugar para todos nesta data"

  Cenário: Borda: datas fora da faixa
    Então a primeira data que pode ser escolhida é 17/01/2027
    E a última data que pode ser escolhida é 10/12/2027

  Cenário: Escolher um voo
    Dado que a lista da data 25/01/2027 está na tela
    Quando o cliente escolhe o JC 2101
    Então a tela segue para os valores com o voo JC 2101 · 25/01/2027 07:00 selecionado
```

## Fora do escopo

- Calcular e mostrar taxa, diferença e total (C04). Neste card, escolher o voo só leva a uma tela que mostra o voo escolhido.
- Mostrar preço na lista de voos.
- Pedidos com mais de um passageiro (C06) e de ida e volta (C07).
- Mudar origem ou destino (C02, motivo M2).

## Dependências

- **Bloqueado por:** C01.
- **Já existe:** a lista "Minhas viagens" com o botão "Remarcar" (C01).
- **Dados:** acrescentar em `dados.js` os voos JC 2101, 2103, 2105, 2107, 2109, 2111 e 2115 e a validade dos bilhetes, conforme [dados de teste](../dados-de-teste.md).

## Tarefas por frente

Cada linha vira uma subtarefa, filha desta história. Valem os Padrões do protótipo do [épico](../epico.md) (PP-1 a PP-7).

| Subtarefa | Quem pega |
|---|---|
| [Dados] Acrescentar os voos GRU → SSA e a validade dos bilhetes em `dados.js` | Agente |
| [Regras] Criar em `regras.js` a função que lista os voos de uma data (mesma rota, partida depois de agora + 48 h, com lugar, em ordem de horário) e a faixa de datas permitida, com um teste por cenário | Agente |
| [Tela] Criar a tela "Remarcar ida", com o campo de data, a lista de voos e a escolha do voo | Agente |
| [Conferência] Conferir os eixos Card e Padrões e registrar os desvios | Analista |

## Definição de pronto

- [ ] As 4 subtarefas concluídas
- [ ] Os 5 cenários conferidos na tela
- [ ] `node --test` sem falhas, incluindo os testes dos cards anteriores
- [ ] Desvios, se houver, registrados na tabela "card × entrega × desvio"

---

# Subtarefas de C03

## [Dados] Voos para remarcação
**O que fazer:** acrescentar em `dados.js` os 7 voos GRU → SSA da tabela "Voos disponíveis" e a data de fim da validade (10/12/2027).
**Regras:** RN-007, RN-009
**Cenários que ela prova:** dá a base dos 5 cenários de C03
**Padrões:** PP-1, PP-6, PP-7
**Pronto quando:** os 7 voos existem em `dados.js`, com os mesmos valores dos dados de teste.

## [Regras] Listar voos e limitar as datas
**O que fazer:** criar em `regras.js` a função que recebe o pedido, a data e o agora e devolve os voos da mesma rota que partem depois de agora + 48 horas e têm lugar para todos, em ordem de horário; e a função que devolve a primeira e a última data permitidas.
**Regras:** RN-005, RN-007, RN-009, RN-019
**Cenários que ela prova:** os 5 cenários de C03
**Padrões:** PP-3, PP-4
**Pronto quando:** `node --test` roda um teste por cenário, todos passando.

## [Tela] Tela "Remarcar ida"
**O que fazer:** fazer o botão "Remarcar" abrir a tela com o campo de data (limitado à faixa permitida), a lista de voos ou a mensagem de "sem voos", e a escolha de um voo.
**Regras:** RN-007, RN-009
**Cenários que ela prova:** os 5 cenários de C03, na tela
**Padrões:** PP-2, PP-5, PP-7
**Pronto quando:** dá para escolher a data e o voo só com o teclado.

## [Conferência] Conferir a entrega de C03
**Eixo Card:**
1. Abrir o pedido ABC123, clicar em "Remarcar" e seguir os 5 cenários.
2. Rodar `node --test` na pasta `prototipo`.

**Eixo Padrões:**
1. PP-7: o código dos cards anteriores só mudou para ligar o botão "Remarcar".
2. PP-3: a regra das 48 horas usa o agora simulado.

**Pronto quando:** cada cenário e cada padrão tem "passou" ou um desvio registrado.
