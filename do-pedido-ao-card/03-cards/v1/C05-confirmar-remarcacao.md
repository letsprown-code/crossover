# C05 · Confirmar a remarcação e ver o pedido atualizado

| Versão | Dona | Situação | Bloqueado por | SpecGuard |
|---|---|---|---|---|
| v1 | Letícia Santana (Analista de Requisitos) | Rascunho para aprovação | C04 | Pronta · 100 · 10 de 10 (rodada 2) |

> 📌 Cenário, empresa, pessoas e datas **simulados**.

## Contexto

Com os valores na tela, o cliente decide. Este card fecha a remarcação voluntária de pedidos com **um passageiro e só ida**: aceite da política, pagamento simulado e pedido atualizado. Fontes: [regras de negócio](../../02-regras/regras-de-negocio.md) e [dados de teste](../dados-de-teste.md).

## Objetivo

O cliente marca a caixa da política, confirma e vê o pedido com o voo novo, o mesmo localizador e a remarcação no histórico. Se o voo lotar nesse meio-tempo, ele volta para a lista sem ser cobrado.

## Regras

| Código | Resumo |
|---|---|
| RN-013 | "Confirmar" só funciona com a caixa "Li e concordo com a política de remarcação" marcada. Sem a caixa: "Marque a caixa para confirmar." |
| RN-014 | Total maior que zero: pagamento com o cartão salvo (simulado, sempre aprovado). Total zero: confirma sem pagamento. |
| RN-015 | Depois de confirmar: voo novo no pedido, mesmo localizador e registro no histórico (data, trecho, voo antigo, voo novo e total). |
| RN-016 | Voo lotou antes da confirmação: "Este voo acabou de lotar. Escolha outro", volta para a lista e nada é cobrado. |
| RN-004 | Removida: não há limite de remarcações. |

## Requisitos não funcionais

| Código | Meta |
|---|---|
| RNF-01 | Desempenho: cada tela aparece em até 1 segundo com os dados de teste, depois do clique. |
| RNF-02 | Segurança: 0 envios de dados para fora da página, nada gravado no navegador, só dados fictícios. |
| RNF-03 | Acessibilidade: WCAG 2.2, nível AA. |

## Critérios de aceite

```gherkin
# language: pt
Funcionalidade: Confirmar a remarcação

  Contexto:
    Dado que o agora simulado é 15/01/2027 às 10:00

  Cenário: Confirmar sem marcar a política
    Dado o resumo de valores do pedido ABC123 com o voo JC 2101 · 25/01/2027 07:00
    Quando o cliente clica em "Confirmar" sem marcar "Li e concordo com a política de remarcação"
    Então a remarcação não é feita
    E a tela mostra "Marque a caixa para confirmar."

  Cenário: Confirmar com valor a pagar
    Dado o resumo de valores do pedido ABC123 com o voo JC 2101 · 25/01/2027 07:00 e total R$ 150,00
    Quando o cliente marca a caixa da política e clica em "Confirmar"
    Então a tela mostra "Pagamento de R$ 150,00 aprovado (simulado)."
    E o pedido ABC123 mostra o voo JC 2101 · 25/01/2027 07:00
    E o histórico do pedido ABC123 mostra "15/01/2027 10:00 · Ida · JC 1001 · 20/01/2027 08:00 → JC 2101 · 25/01/2027 07:00 · R$ 150,00"

  Cenário: Confirmar com total zero
    Dado o resumo de valores do pedido BCD234 com o voo JC 2101 · 25/01/2027 07:00 e total R$ 0,00
    Quando o cliente marca a caixa da política e clica em "Confirmar"
    Então a tela mostra "Remarcação confirmada sem cobrança."
    E o pedido BCD234 mostra o voo JC 2101 · 25/01/2027 07:00

  Cenário: O voo lotou antes da confirmação
    Dado o resumo de valores do pedido ABC123 com o voo JC 2115 · 25/01/2027 16:00
    Quando o cliente marca a caixa da política e clica em "Confirmar"
    Então a tela mostra "Este voo acabou de lotar. Escolha outro"
    E volta para a lista de voos de 25/01/2027, sem o JC 2115
    E nenhum pagamento aparece

  Cenário: Remarcar de novo depois de remarcar
    Dado que o pedido ABC123 já foi remarcado para o JC 2101 · 25/01/2027 07:00
    Então o pedido ABC123 continua mostrando o botão "Remarcar"
```

## Fora do escopo

- Pagamento real, escolha de cartão e recibo.
- Vários passageiros (C06) e ida e volta (C07).
- Guardar as mudanças depois que a página é recarregada: no protótipo, recarregar volta aos dados de teste.

## Dependências

- **Bloqueado por:** C04.
- **Já existe:** o resumo de valores com o botão "Continuar" (C04).
- **Dados:** o voo JC 2115 já vem marcado como "lota na confirmação" em [dados de teste](../dados-de-teste.md). Acrescentar em `dados.js` o histórico vazio de cada pedido.

## Tarefas por frente

Cada linha vira uma subtarefa, filha desta história. Valem os Padrões do protótipo do [épico](../epico.md) (PP-1 a PP-7).

| Subtarefa | Quem pega |
|---|---|
| [Dados] Acrescentar o histórico vazio de cada pedido e a marca "lota na confirmação" do JC 2115 | Agente |
| [Regras] Criar em `regras.js` a função que confirma a remarcação (aceite, lotação, pagamento simulado, pedido atualizado e histórico), com um teste por cenário | Agente |
| [Tela] Criar a caixa da política, o botão "Confirmar", as mensagens e o histórico no pedido | Agente |
| [Conferência] Conferir os eixos Card e Padrões e registrar os desvios | Analista |

## Definição de pronto

- [ ] As 4 subtarefas concluídas
- [ ] Os 5 cenários conferidos na tela
- [ ] `node --test` sem falhas, incluindo os testes dos cards anteriores
- [ ] Desvios, se houver, registrados na tabela "card × entrega × desvio"

---

# Subtarefas de C05

## [Dados] Histórico e lotação
**O que fazer:** acrescentar em `dados.js` um histórico vazio em cada pedido e a marca "lota na confirmação" no voo JC 2115.
**Regras:** RN-015, RN-016
**Cenários que ela prova:** dá a base de "Confirmar com valor a pagar" e "O voo lotou antes da confirmação"
**Padrões:** PP-1, PP-6, PP-7
**Pronto quando:** os dados batem com os dados de teste.

## [Regras] Confirmar a remarcação
**O que fazer:** criar em `regras.js` a função que recebe o pedido, o voo novo, o aceite e o agora, e devolve: recusa sem aceite; recusa por lotação; ou pedido atualizado, com o pagamento simulado quando o total for maior que zero e a linha no histórico.
**Regras:** RN-013, RN-014, RN-015, RN-016
**Cenários que ela prova:** os 5 cenários de C05
**Padrões:** PP-3, PP-4
**Pronto quando:** `node --test` roda um teste por cenário, todos passando.

## [Tela] Confirmação e histórico
**O que fazer:** no resumo de valores, trocar "Continuar" pela caixa da política e pelo botão "Confirmar"; mostrar as mensagens dos cenários; mostrar o histórico em cada pedido da lista.
**Regras:** RN-013 a RN-016
**Cenários que ela prova:** os 5 cenários de C05, na tela
**Padrões:** PP-2, PP-5, PP-7
**Pronto quando:** dá para marcar a caixa e confirmar só com o teclado.

## [Conferência] Conferir a entrega de C05
**Eixo Card:**
1. Seguir os 5 cenários na tela, recarregando a página entre um e outro.
2. Rodar `node --test` na pasta `prototipo`.

**Eixo Padrões:**
1. PP-3: a data do histórico é o agora simulado, não a do computador.
2. PP-7: o código dos cards anteriores só mudou para ligar a confirmação.

**Pronto quando:** cada cenário e cada padrão tem "passou" ou um desvio registrado.
