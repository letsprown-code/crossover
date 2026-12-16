# Do pedido ao card · Requisitos para agentes de código

> 📌 **Transparência:** a Viagens Ipê é uma agência de viagens **fictícia**, e a Aérea Jacarandá é uma companhia **fictícia**. Pessoas, pedidos, voos, valores e datas (`jan/2027 — período simulado`) são **simulados** para demonstração. A política de remarcação foi escrita de forma coerente com a Resolução nº 400/2016 da ANAC (Agência Nacional de Aviação Civil) e com a prática das companhias aéreas brasileiras, mas os valores não são de nenhuma empresa real.

## O que este case mostra

O ciclo completo de um pedido do negócio até a entrega de um **agente de código**: conversa com o negócio, regras, cards escritos para o agente, revisão com o **SpecGuard**, implementação pelo **Claude Code**, conferência da entrega e card v2 quando algo não sai como pedido.

> Eu não programo. Neste case, quem escreve o código é o agente. O meu trabalho é escrever cards que o agente consiga seguir e conferir se a entrega atende ao pedido.

![Ciclo do projeto em raias: negócio, analista, SpecGuard, Jira e Claude Code](diagramas/ciclo-do-projeto.svg)

*Leitura do diagrama: o negócio faz o pedido; a analista levanta as regras e escreve o card; o SpecGuard revisa; o card vai para o Jira; o Claude Code implementa uma subtarefa por vez; a analista confere e, se houver desvio, escreve o card v2. A tabela completa está em [diagramas](diagramas/README.md).*

## A demanda

O atendimento gasta tempo com remarcações simples e erra cálculos de taxa e diferença. O cliente espera para descobrir o que podia ver sozinho. A solução é a **remarcação pelo autosserviço** em "Minhas viagens", com dois caminhos:

| Caminho | Quem dispara | O que acontece |
|---|---|---|
| Remarcação **voluntária** | O cliente | Ele confere se a tarifa permite, escolhe o voo novo, vê taxa e diferença e confirma |
| Remarcação **involuntária** | A companhia, ao alterar ou cancelar o voo | Ele aceita o voo proposto ou escolhe outro, sem custo; para receber o valor de volta, vai ao atendimento |

## Etapas

| # | Etapa | Onde ver | Situação |
|---|---|---|---|
| 1 | Conversa com o negócio e necessidade real | [01-negocio](01-negocio/conversa-com-o-negocio.md) | ✅ Pronta |
| 2 | Regras (`RN-001`…), exceções, dependências e requisitos não funcionais | [02-regras](02-regras/regras-de-negocio.md) | ✅ Rascunho 0.5 |
| 3 | Épico quebrado em 8 cards (fatias verticais, com "bloqueado por") | [03-cards/epico.md](03-cards/epico.md) | ✅ Pronta |
| 4 | Modelo de card para agente e os 8 cards, revisados pelo SpecGuard | [modelo](03-cards/modelo-de-card.md) · [cards](03-cards/v1/) · [SpecGuard](04-specguard/README.md) | ✅ Prontos para o time |
| 5 | O Claude Code implementa os cards num protótipo | `prototipo/` | ⏳ A começar |
| 6 | Tabela "card × entrega × desvio" e card v2 dos que falharem | — | ⏳ A começar |
| 7 | README com os aprendizados | — | ⏳ A começar |

## Diagramas

| Diagrama | O que mostra |
|---|---|
| [Ciclo do projeto](diagramas/ciclo-do-projeto.svg) | Do pedido ao card v2, quem faz cada passo |
| [Diagrama C4 Nível 1 (Contexto)](diagramas/n1-contexto.svg) | Quem usa a remarcação e com quem ela conversa |
| [Fluxo da remarcação em raias](diagramas/fluxo-remarcacao.svg) | Os gatilhos e os caminhos da voluntária e da involuntária |

A [página interativa dos diagramas, aberta no navegador](https://letsprown-code.github.io/crossover/do-pedido-ao-card/diagramas/) permite destacar cada caixa, ampliar e baixar os SVGs.

## Como foi feito

Requisitos, cards e conferência pela **Letícia Santana**, com apoio de agentes de IA sob revisão humana. Os cards também ficam no Jira, no espaço "Sistema de Remarcação de Passagens" (chave DPC), com épico, histórias, subtarefas e vínculos de dependência.

### Onde entra o SpecGuard

O **SpecGuard** é a skill de revisão de requisitos criada pela Letícia (versão 2, de dezembro de 2026, que roda em qualquer IA). Ele compara cada card com as regras de negócio, dá nota, conta a prontidão e aponta o que falta, sem inventar dado. Aqui ele foi usado como ferramenta: cada card passou por duas rodadas antes de ir para o Jira, e o C06 por uma terceira, depois de uma correção nas regras.

| | SpecGuard | Este case |
|---|---|---|
| O que é | A ferramenta que revisa a spec antes do time | O processo inteiro, do pedido à entrega do agente |
| Onde atua | Etapa 4: antes de o card chegar ao agente | Etapas 1 a 7 |
| O que mostrou aqui | Na rodada 1, faltavam dona, requisitos não funcionais com número, mensagens de erro e cenários de erro e borda | Os cards corrigidos chegaram ao agente com nota 100 |

As saídas completas das rodadas estão em [04-specguard](04-specguard/README.md).

> 💡 **Nota de estudo:** um card para agente é lido ao pé da letra. O que o card não diz, o agente decide sozinho. Por isso o modelo deste case tem "Fora do escopo", "Dados de teste" e "Como conferir" em todo card.
