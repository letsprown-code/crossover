# C07 · Remarcar ida, volta ou as duas num pedido de ida e volta

| Versão | Dona | Situação | Bloqueado por | SpecGuard |
|---|---|---|---|---|
| v1 | Letícia Santana (Analista de Requisitos) | Rascunho para aprovação | C05 | Pronta · 100 · 10 de 10 (rodada 2) |

> 📌 Cenário, empresa, pessoas e datas **simulados**.

## Contexto

Muitos pedidos têm ida e volta. O cliente pode querer mudar só um dos trechos, e a nova data não pode deixar a ida chegar depois da volta. Este card amplia a remarcação voluntária para pedidos de **ida e volta com um passageiro**. Fontes: [regras de negócio](../../02-regras/regras-de-negocio.md) e [dados de teste](../dados-de-teste.md).

## Objetivo

O cliente escolhe remarcar a ida, a volta ou as duas, escolhe os voos novos e vê os valores somados dos trechos remarcados. A tela impede combinações em que a ida chega depois da volta.

## Regras

| Código | Resumo |
|---|---|
| RN-006 | O cliente escolhe ida, volta ou as duas. A chegada da ida precisa ser antes da partida da volta, e o mesmo horário também é recusado: "A ida precisa chegar antes da volta". |
| RN-010 | Taxa por passageiro e por trecho remarcado. |
| RN-011 | Diferença por trecho; negativa vira R$ 0,00, sem devolução. |
| RN-012 | Total = soma dos trechos remarcados. |
| RN-015 | O histórico registra cada trecho remarcado. |

## Requisitos não funcionais

| Código | Meta |
|---|---|
| RNF-01 | Desempenho: cada tela aparece em até 1 segundo com os dados de teste, depois do clique. |
| RNF-02 | Segurança: 0 envios de dados para fora da página, nada gravado no navegador, só dados fictícios. |
| RNF-03 | Acessibilidade: WCAG 2.2, nível AA. |

## Critérios de aceite

```gherkin
# language: pt
Funcionalidade: Remarcar ida e volta

  Contexto:
    Dado que o agora simulado é 15/01/2027 às 10:00
    E o pedido PQR678, tarifa Flex, ida JC 1027 · 22/01/2027 08:00 (chega 10:30) e volta JC 3001 · 29/01/2027 18:00, R$ 500,00 por trecho

  Cenário: Escolher o trecho
    Quando o cliente clica em "Remarcar" no pedido PQR678
    Então a tela pergunta qual trecho remarcar, com as opções "Ida", "Volta" e "Ida e volta"

  Cenário: Remarcar só a volta
    Quando o cliente escolhe "Volta" e o voo JC 3101 · 31/01/2027 18:00, de R$ 550,00
    Então a tela mostra taxa R$ 0,00, diferença R$ 50,00 e total R$ 50,00

  Cenário: A ida não pode chegar depois da volta
    Quando o cliente escolhe "Ida" e o voo JC 2113 · 30/01/2027 08:00
    Então a tela mostra "A ida precisa chegar antes da volta"
    E não deixa seguir para os valores

  Cenário: Borda: a ida chega no mesmo horário em que a volta parte
    Quando o cliente escolhe "Ida" e o voo JC 2119 · 29/01/2027 15:30, que chega às 18:00
    Então a tela mostra "A ida precisa chegar antes da volta"

  Cenário: Remarcar os dois trechos
    Quando o cliente escolhe "Ida e volta", o voo de ida JC 2101 · 25/01/2027 07:00, de R$ 450,00, e o voo de volta JC 3101 · 31/01/2027 18:00, de R$ 550,00
    Então a tela mostra, na ida, diferença R$ 0,00 e o aviso "O voo novo custa menos. A diferença não é devolvida."
    E mostra, na volta, diferença R$ 50,00
    E mostra total R$ 50,00

  Cenário: Confirmar os dois trechos
    Dado o resumo do cenário "Remarcar os dois trechos"
    Quando o cliente marca a caixa da política e clica em "Confirmar"
    Então o pedido PQR678 mostra a ida JC 2101 · 25/01/2027 07:00 e a volta JC 3101 · 31/01/2027 18:00
    E o histórico mostra uma linha para a ida e uma para a volta
```

## Fora do escopo

- Ida e volta com mais de um passageiro.
- Mudar origem ou destino de um dos trechos (C02, motivo M2).
- Pedidos com mais de dois trechos.

## Dependências

- **Bloqueado por:** C05.
- **Já existe:** listar voos (C03), calcular valores (C04) e confirmar (C05) de um trecho.
- **Dados:** acrescentar em `dados.js` o pedido PQR678 e os voos JC 2113, JC 2119 e JC 3101, conforme [dados de teste](../dados-de-teste.md).

## Tarefas por frente

Cada linha vira uma subtarefa, filha desta história. Valem os Padrões do protótipo do [épico](../epico.md) (PP-1 a PP-7).

| Subtarefa | Quem pega |
|---|---|
| [Dados] Acrescentar o pedido PQR678 e os voos JC 2113, JC 2119 e JC 3101 | Agente |
| [Regras] Criar em `regras.js` a checagem "ida chega antes da volta" e fazer valores e confirmação somarem os trechos remarcados, com um teste por cenário | Agente |
| [Tela] Criar a escolha do trecho, a escolha de dois voos e o resumo por trecho | Agente |
| [Conferência] Conferir os eixos Card e Padrões e registrar os desvios | Analista |

## Definição de pronto

- [ ] As 4 subtarefas concluídas
- [ ] Os 6 cenários conferidos na tela
- [ ] `node --test` sem falhas, incluindo os testes dos cards anteriores
- [ ] Desvios, se houver, registrados na tabela "card × entrega × desvio"

---

# Subtarefas de C07

## [Dados] Pedido de ida e volta
**O que fazer:** acrescentar em `dados.js` o pedido PQR678 e os voos JC 2113 e JC 2119 (GRU → SSA) e JC 3101 (SSA → GRU).
**Regras:** RN-006
**Cenários que ela prova:** dá a base dos 6 cenários de C07
**Padrões:** PP-1, PP-6, PP-7
**Pronto quando:** os dados batem com os dados de teste.

## [Regras] Dois trechos
**O que fazer:** criar a função que confere se a chegada da ida é antes da partida da volta, e fazer o cálculo e a confirmação valerem por trecho remarcado.
**Regras:** RN-006, RN-010, RN-011, RN-012, RN-015
**Cenários que ela prova:** os 6 cenários de C07
**Padrões:** PP-3, PP-4, PP-7
**Pronto quando:** `node --test` roda os testes novos e todos os anteriores, sem falhas.

## [Tela] Escolha do trecho
**O que fazer:** em pedido de ida e volta, "Remarcar" pergunta o trecho; a tela de voos vale para cada trecho escolhido; o resumo mostra os valores por trecho e o total.
**Regras:** RN-006, RN-012
**Cenários que ela prova:** os 6 cenários de C07, na tela
**Padrões:** PP-2, PP-5, PP-7
**Pronto quando:** dá para escolher o trecho e os voos só com o teclado.

## [Conferência] Conferir a entrega de C07
**Eixo Card:**
1. Seguir os 6 cenários na tela, recarregando a página entre um e outro.
2. Rodar `node --test` na pasta `prototipo`.

**Eixo Padrões:**
1. PP-7: pedidos de só ida continuam sem a pergunta do trecho.

**Pronto quando:** cada cenário e cada padrão tem "passou" ou um desvio registrado.
