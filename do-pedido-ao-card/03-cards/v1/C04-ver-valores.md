# C04 · Ver taxa, diferença e total antes de confirmar

| Versão | Dona | Situação | Bloqueado por | SpecGuard |
|---|---|---|---|---|
| v1 | Letícia Santana (Analista de Requisitos) | Rascunho para aprovação | C03 | Pronta · 100 · 10 de 10 (rodada 2) |

> 📌 Cenário, empresa, pessoas e datas **simulados**.

## Contexto

O erro de cálculo de taxa e diferença era uma das principais queixas do atendimento. Este card mostra ao cliente, antes de confirmar, quanto ele vai pagar e por quê. Vale para pedidos com **um passageiro e só ida**. Fontes: [conversa com o negócio](../../01-negocio/conversa-com-o-negocio.md), [regras de negócio](../../02-regras/regras-de-negocio.md) e [dados de teste](../dados-de-teste.md).

## Objetivo

Depois de escolher o voo novo, o cliente vê o resumo de valores: voo atual, voo novo, taxa, diferença e total. Quando o voo novo é mais barato, ele vê o aviso de que a diferença não é devolvida.

## Regras

| Código | Resumo |
|---|---|
| RN-010 | Taxa por passageiro e por trecho: Clássica R$ 150,00 · Flex R$ 0,00. |
| RN-011 | Diferença = preço do voo novo − preço pago. Se for negativa, vira R$ 0,00, não há devolução, e a tela avisa. |
| RN-012 | Total = taxas + diferenças, em reais, com 2 casas. |
| RN-031 | Voo novo sem preço informado: a tela não calcula e mostra "Não foi possível calcular. Fale com o atendimento." |

## Requisitos não funcionais

| Código | Meta |
|---|---|
| RNF-01 | Desempenho: cada tela aparece em até 1 segundo com os dados de teste, depois do clique. |
| RNF-02 | Segurança: 0 envios de dados para fora da página, nada gravado no navegador, só dados fictícios. |
| RNF-03 | Acessibilidade: WCAG 2.2, nível AA. |

## Critérios de aceite

```gherkin
# language: pt
Funcionalidade: Ver os valores da remarcação

  Cenário: Clássica, voo novo mais caro
    Dado o pedido ABC123, tarifa Clássica, preço pago R$ 500,00
    Quando o cliente escolhe o voo JC 2109 · 17/01/2027 15:00, de R$ 700,00
    Então a tela mostra taxa R$ 150,00, diferença R$ 200,00 e total R$ 350,00

  Cenário: Clássica, voo novo mais barato
    Dado o pedido ABC123, tarifa Clássica, preço pago R$ 500,00
    Quando o cliente escolhe o voo JC 2101 · 25/01/2027 07:00, de R$ 450,00
    Então a tela mostra taxa R$ 150,00, diferença R$ 0,00 e total R$ 150,00
    E mostra "O voo novo custa menos. A diferença não é devolvida."

  Cenário: Borda: voo novo com o mesmo preço
    Dado o pedido ABC123, tarifa Clássica, preço pago R$ 500,00
    Quando o cliente escolhe o voo JC 2105 · 25/01/2027 19:00, de R$ 500,00
    Então a tela mostra taxa R$ 150,00, diferença R$ 0,00 e total R$ 150,00
    E não mostra o aviso de diferença não devolvida

  Cenário: Flex, voo novo mais barato
    Dado o pedido BCD234, tarifa Flex, preço pago R$ 600,00
    Quando o cliente escolhe o voo JC 2101 · 25/01/2027 07:00, de R$ 450,00
    Então a tela mostra taxa R$ 0,00, diferença R$ 0,00 e total R$ 0,00
    E mostra "O voo novo custa menos. A diferença não é devolvida."

  Cenário: Flex, voo novo mais caro
    Dado o pedido BCD234, tarifa Flex, preço pago R$ 600,00
    Quando o cliente escolhe o voo JC 2109 · 17/01/2027 15:00, de R$ 700,00
    Então a tela mostra taxa R$ 0,00, diferença R$ 100,00 e total R$ 100,00

  Cenário: Erro: voo novo sem preço
    Dado o pedido ABC123, tarifa Clássica, preço pago R$ 500,00
    Quando o cliente escolhe o voo JC 2117 · 27/01/2027 08:00, sem preço informado
    Então a tela não mostra taxa, diferença nem total
    E mostra "Não foi possível calcular. Fale com o atendimento."
```

O resumo também mostra o voo atual e o voo novo, no formato "código · data hora".

## Fora do escopo

- Confirmar e pagar (C05). Neste card, o resumo tem o botão "Continuar", que ainda não faz nada.
- Valores com mais de um passageiro (C06) e com dois trechos (C07).
- Devolver qualquer valor ao cliente.

## Dependências

- **Bloqueado por:** C03.
- **Já existe:** a escolha do voo novo (C03).
- **Dados:** acrescentar em `dados.js` o voo JC 2117, sem preço. Usa os preços pagos e os preços dos voos de [dados de teste](../dados-de-teste.md).

## Tarefas por frente

Cada linha vira uma subtarefa, filha desta história. Valem os Padrões do protótipo do [épico](../epico.md) (PP-1 a PP-7).

| Subtarefa | Quem pega |
|---|---|
| [Dados] Acrescentar o voo JC 2117, sem preço | Agente |
| [Regras] Criar em `regras.js` a função que calcula taxa, diferença, total e se o aviso aparece, ou que recusa o cálculo sem preço, com um teste por cenário | Agente |
| [Tela] Criar a tela de resumo de valores, com o aviso de diferença não devolvida e o botão "Continuar" | Agente |
| [Conferência] Conferir os eixos Card e Padrões e registrar os desvios | Analista |

## Definição de pronto

- [ ] As 4 subtarefas concluídas
- [ ] Os 6 cenários conferidos na tela
- [ ] `node --test` sem falhas, incluindo os testes dos cards anteriores
- [ ] Desvios, se houver, registrados na tabela "card × entrega × desvio"

---

# Subtarefas de C04

## [Dados] Voo sem preço
**O que fazer:** acrescentar em `dados.js` o voo JC 2117 · 27/01/2027 08:00, sem preço, com 4 lugares.
**Regras:** RN-031
**Cenários que ela prova:** dá a base de "Erro: voo novo sem preço"
**Padrões:** PP-1, PP-6, PP-7
**Pronto quando:** o voo existe em `dados.js` sem preço, como nos dados de teste.

## [Regras] Calcular os valores
**O que fazer:** criar em `regras.js` a função que recebe a tarifa, o preço pago e o preço do voo novo e devolve taxa, diferença, total e se o aviso de não devolução aparece. Contas em centavos, para não errar arredondamento.
**Regras:** RN-010, RN-011, RN-012, RN-031
**Cenários que ela prova:** os 6 cenários de C04
**Padrões:** PP-4
**Pronto quando:** `node --test` roda um teste por cenário, todos passando.

## [Tela] Resumo de valores
**O que fazer:** mostrar o voo atual, o voo novo, taxa, diferença e total no formato "R$ 150,00", o aviso quando couber e o botão "Continuar". Para voo sem preço, mostrar só a mensagem da RN-031.
**Regras:** RN-011, RN-012, RN-031
**Cenários que ela prova:** os 6 cenários de C04, na tela
**Padrões:** PP-2, PP-5, PP-7
**Pronto quando:** os valores aparecem iguais aos cenários, e o aviso é texto, não só cor.

## [Conferência] Conferir a entrega de C04
**Eixo Card:**
1. Para cada cenário, abrir o pedido, escolher a data e o voo, e comparar os valores.
2. Rodar `node --test` na pasta `prototipo`.

**Eixo Padrões:**
1. PP-5: o aviso de não devolução é lido como texto.
2. PP-7: o código dos cards anteriores só mudou para ligar a escolha do voo ao resumo.

**Pronto quando:** cada cenário e cada padrão tem "passou" ou um desvio registrado.
