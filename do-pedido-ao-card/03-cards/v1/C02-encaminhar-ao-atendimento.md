# C02 · Ser encaminhado ao atendimento com o motivo e um resumo pronto

| Versão | Dona | Situação | Bloqueado por | SpecGuard |
|---|---|---|---|---|
| v1 | Letícia Santana (Analista de Requisitos) | Rascunho para aprovação | C01 | Pronta · 100 · 10 de 10 (rodada 2) |

> 📌 Cenário, empresa, pessoas e datas **simulados**.

## Contexto

Alguns casos não podem ser resolvidos pelo autosserviço. Hoje o cliente chega ao chat sem contexto, e o atendimento pergunta tudo de novo. Este card leva o cliente ao atendimento já com o motivo e um resumo pronto. Fontes: [conversa com o negócio](../../01-negocio/conversa-com-o-negocio.md), [regras de negócio](../../02-regras/regras-de-negocio.md) e [dados de teste](../dados-de-teste.md).

## Objetivo

Quando o caso precisa de uma pessoa (motivos M1 e M2), o cliente clica em "Falar com o atendimento" e vê o resumo que vai para o atendimento: localizador, trecho e motivo.

## Regras

| Código | Resumo |
|---|---|
| RN-002 | Menos de 48 horas para o embarque na voluntária: motivo M1. |
| RN-003 | Tarifa Promocional não remarca nem pelo atendimento. |
| RN-005 | Mudar origem ou destino: motivo M2. |
| RN-020 | Mais de um impedimento: vale o primeiro da ordem situação → passageiro com bilhete cancelado → tarifa → prazo. |
| RN-030 | "Quero mudar origem ou destino" só aparece em pedidos que podem ser remarcados pelo autosserviço. |
| RN-018 | O resumo traz localizador, trecho e motivo. No protótipo, só aparece na tela: nada é enviado. |
| RN-029 | Involuntária com menos de 48 horas: o cliente fala direto com a companhia (M7), não com o atendimento da agência. |

Textos dos motivos M1, M2 e M7: tabela "Motivos" das regras de negócio.

## Requisitos não funcionais

| Código | Meta |
|---|---|
| RNF-01 | Desempenho: cada tela aparece em até 1 segundo com os dados de teste, depois do clique. |
| RNF-02 | Segurança: 0 envios de dados para fora da página, nada gravado no navegador, só dados fictícios. |
| RNF-03 | Acessibilidade: WCAG 2.2, nível AA. |

## Critérios de aceite

```gherkin
# language: pt
Funcionalidade: Encaminhar ao atendimento

  Contexto:
    Dado que o agora simulado é 15/01/2027 às 10:00
    E que o cliente abriu "Minhas viagens"

  Cenário: Menos de 48 horas para o embarque
    Dado o pedido CDE345, com o motivo M1 na lista
    Quando o cliente clica em "Falar com o atendimento" no pedido CDE345
    Então a tela mostra o resumo "Localizador: CDE345 · Trecho: ida GRU → SSA · Motivo: Faltam menos de 48 horas para o embarque."
    E mostra "Protótipo: nada foi enviado."

  Cenário: Quer mudar origem ou destino
    Dado o pedido ABC123, que mostra o botão "Remarcar"
    Quando o cliente clica em "Quero mudar origem ou destino" no pedido ABC123
    Então a tela mostra o resumo "Localizador: ABC123 · Trecho: ida GRU → SSA · Motivo: A mudança de origem ou destino é feita pelo atendimento."

  Cenário: Tarifa Promocional não vai para o atendimento
    Dado o pedido DEF456, com a tarifa Promocional
    Então o pedido DEF456 não mostra "Falar com o atendimento"
    E não mostra "Quero mudar origem ou destino"

  Cenário: Borda: tarifa Promocional com menos de 48 horas
    Dado o pedido HIJ890, Emitido, tarifa Promocional, embarque em 15/01/2027 às 18:00
    Então o pedido HIJ890 mostra só "Sua tarifa não permite remarcação"
    E não mostra "Falar com o atendimento" nem "Quero mudar origem ou destino"

  Cenário: Involuntária com menos de 48 horas vai para a companhia
    Dado o pedido JKL012, Alterado pela companhia, com embarque em 16/01/2027 às 20:00
    Então o pedido JKL012 não mostra "Falar com o atendimento"
    E mostra "Faltam menos de 48 horas para o embarque. Fale direto com a companhia aérea."

  Cenário: Voltar para a lista
    Dado que a tela mostra o resumo do pedido CDE345
    Quando o cliente clica em "Voltar para Minhas viagens"
    Então a tela mostra a lista de pedidos
```

## Fora do escopo

- Enviar o resumo de verdade (chat, e-mail ou outro canal).
- Os motivos M4 (C06), M5 e M6 (C08). Este card cria a tela de resumo, que esses cards reaproveitam.
- Qualquer mudança nas regras de elegibilidade do C01.

## Dependências

- **Bloqueado por:** C01.
- **Já existe:** a lista "Minhas viagens" e a função que diz se o pedido pode ser remarcado ou qual é o motivo (C01).
- **Dados:** nenhum dado novo. Usa os pedidos CDE345, ABC123, DEF456, HIJ890 e JKL012 de [dados de teste](../dados-de-teste.md).

## Tarefas por frente

Cada linha vira uma subtarefa, filha desta história. Valem os Padrões do protótipo do [épico](../epico.md) (PP-1 a PP-7).

| Subtarefa | Quem pega |
|---|---|
| [Regras] Criar em `regras.js` a função que monta o resumo (localizador, trecho e texto do motivo), com um teste por motivo (M1 e M2) | Agente |
| [Tela] Criar a tela de resumo para o atendimento e os botões "Falar com o atendimento" (M1) e "Quero mudar origem ou destino" (M2) na lista | Agente |
| [Conferência] Conferir os eixos Card e Padrões e registrar os desvios | Analista |

## Definição de pronto

- [ ] As 3 subtarefas concluídas
- [ ] Os 6 cenários conferidos na tela
- [ ] `node --test` sem falhas, incluindo os testes do C01
- [ ] Desvios, se houver, registrados na tabela "card × entrega × desvio"

---

# Subtarefas de C02

## [Regras] Montar o resumo para o atendimento
**O que fazer:** criar em `regras.js` a função que recebe o pedido, o trecho e o motivo e devolve o texto do resumo, com um teste para M1 e um para M2.
**Regras:** RN-018, textos de M1 e M2
**Cenários que ela prova:** "Menos de 48 horas para o embarque" e "Quer mudar origem ou destino"
**Padrões:** PP-1, PP-4, PP-7
**Pronto quando:** `node --test` roda os testes novos e os do C01, todos passando.

## [Tela] Tela de resumo e botões
**O que fazer:** acrescentar na lista o botão "Falar com o atendimento" nos pedidos com M1 e o link "Quero mudar origem ou destino" nos pedidos que mostram "Remarcar". Criar a tela de resumo, com o aviso "Protótipo: nada foi enviado." e o botão "Voltar para Minhas viagens".
**Regras:** RN-003, RN-005, RN-018, RN-020, RN-029, RN-030
**Cenários que ela prova:** os 6 cenários de C02, na tela
**Padrões:** PP-2, PP-5, PP-6, PP-7
**Pronto quando:** os 6 cenários aparecem na tela, e os botões funcionam pelo teclado.

## [Conferência] Conferir a entrega de C02
**Eixo Card:**
1. Abrir `prototipo/index.html` e seguir cada cenário pelo localizador.
2. Rodar `node --test` na pasta `prototipo`.

**Eixo Padrões:**
1. PP-7: o código do C01 só mudou para acrescentar os botões.
2. PP-5: chegar ao resumo e voltar usando só o teclado.

**Pronto quando:** cada cenário e cada padrão tem "passou" ou um desvio registrado.
