# Diagramas · Do pedido ao card

> 📌 **Transparência:** a Viagens Ipê é uma agência fictícia. Cenário e dados simulados.

Abra a [página interativa dos diagramas no navegador](https://letsprown-code.github.io/crossover/do-pedido-ao-card/diagramas/) para destacar cada caixa, ampliar e baixar os SVGs. Os diagramas são gerados por [`ferramentas/diagramas.py`](../ferramentas/diagramas.py).

| Diagrama | Arquivo |
|---|---|
| Ciclo do projeto | [`ciclo-do-projeto.svg`](ciclo-do-projeto.svg) |
| Diagrama C4 Nível 1 (Contexto) | [`n1-contexto.svg`](n1-contexto.svg) |
| Fluxo da remarcação em raias | [`fluxo-remarcacao.svg`](fluxo-remarcacao.svg) |

---

## 1. Ciclo do projeto

![Ciclo do projeto em raias: negócio, analista, SpecGuard, Jira e Claude Code](ciclo-do-projeto.svg)

| # | Quem | O que faz | Sai para |
|---|---|---|---|
| 1 | Analista | Conversa com o negócio e mapeia regras e exceções | 2 |
| 2 | Analista | Escreve o card: história e subtarefas | 3 |
| 3 | SpecGuard | Revisa o card e dá nota e prontidão | Pronto e aprovado? Não: volta ao 2. Sim: 4 |
| 4 | Jira | Recebe épico, história e subtarefas | 5 |
| 5 | Claude Code | Implementa uma subtarefa por vez | 6 |
| 6 | Analista | Confere a entrega nos eixos Card e Padrões | Atende o card? Sim: fim. Não: 7 |
| 7 | Jira | Recebe o card v2, com o desvio registrado | Reabre o 5 |

## 2. Diagrama C4 Nível 1 (Contexto)

![Diagrama C4 Nível 1: cliente, atendimento, Minhas viagens, companhia aérea e pagamento](n1-contexto.svg)

| De | Para | O que acontece |
|---|---|---|
| Cliente [Pessoa] | Minhas viagens [Sistema] | Consulta e remarca as próprias viagens |
| Minhas viagens | Atendimento [Pessoa] | Encaminha o caso com o motivo (M1, M2, M4, M5 ou M6) |
| Atendimento | Cliente | Resolve o caso: exceções, reembolso e crédito |
| Minhas viagens | Companhia aérea [Sistema externo] | Pede a troca do voo |
| Companhia aérea | Minhas viagens | Informa voos disponíveis, alterações e cancelamentos |
| Minhas viagens | Pagamento [Sistema externo] | Cobra taxa e diferença (simulado no protótipo) |

## 3. Fluxo da remarcação em raias, com os gatilhos

![Fluxo da remarcação em raias: cliente, Minhas viagens, atendimento e companhia aérea](fluxo-remarcacao.svg)

### Gatilhos

| Gatilho | Quem dispara | O que começa | Regra |
|---|---|---|---|
| Cliente quer remarcar | Cliente | Remarcação voluntária | RN-001 a RN-003 |
| Companhia altera ou cancela o voo | Companhia aérea | Remarcação involuntária: a companhia envia o voo proposto e as alternativas | RN-017, RN-021, RN-025 |
| Faltam menos de 48 horas (SLA de segurança da agência) | Relógio | Voluntária: atendimento (M1). Involuntária: falar direto com a companhia (M7) | RN-002, RN-029 |
| Tarifa Promocional | Pedido | Fim: a tarifa não permite remarcação voluntária | RN-003 |
| Voo lota antes da confirmação | Sistema | Volta para a lista de voos, sem cobrança | RN-016 |
| Cliente confirma | Cliente | Cobrança (se o total for maior que zero) e atualização do pedido | RN-013 a RN-015 |
| Cliente quer o valor de volta | Cliente | Atendimento: reembolso ou crédito (M5 ou M6) | RN-022, RN-028 |

### Caminhos

| Caminho | Passos |
|---|---|
| Voluntária | 1 · Abre → tarifa? → 48 h? → 2 · Escolhe data → 3 · Lista voos → 4 · Calcula → 5 · Confirma → lugar? → 6 · Cobra e atualiza |
| Voluntária com menos de 48 h | 1 · Abre → 48 h? não → B · Atendimento (M1) |
| Involuntária com 48 h ou mais | C · Companhia envia alternativas → I1 · Mostra as opções → troca de voo? sim → I2 · Confirma sem custo |
| Involuntária, cliente quer o valor | I1 · Mostra as opções → troca de voo? não → A · Atendimento: reembolso ou crédito (M5 ou M6) |
| Involuntária com menos de 48 h | 48 h? não → fala direto com a companhia (M7) |

> 💡 **Nota de estudo:** num fluxo em raias, o gatilho é o começo de cada caminho. Marcar quem dispara cada um (pessoa, sistema ou relógio) mostra ao agente de código o que é ação do usuário e o que é regra que o sistema roda sozinho.
