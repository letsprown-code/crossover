# Etapa 4 · Modelo de card para agente de código

Um card para agente é lido ao pé da letra. O que não está escrito, o agente decide sozinho. Por isso, o card tem blocos fixos, sempre na mesma ordem.

O card tem duas partes:

- **A história:** o que o cliente ganha e como provar. É curta, para caber numa leitura.
- **As subtarefas:** o trabalho dividido por frente. No Jira, cada uma é um **card do tipo subtarefa, filho da história**, com situação e responsável próprios. Numa squad, cada pessoa pega uma; aqui, o agente pega as de construção, e a analista pega a de conferência.

## A história

| # | Bloco | Pergunta que o bloco responde |
|---|---|---|
| 1 | **Cabeçalho** | Qual card, qual versão, quem é a dona, quem bloqueia, qual foi a nota do SpecGuard? |
| 2 | **Contexto** | Para quem é e qual problema resolve? |
| 3 | **Objetivo** | O que a pessoa consegue fazer quando o card estiver pronto? |
| 4 | **Regras** | Quais regras de negócio (pelo código) o card cumpre? |
| 4a | **Requisitos não funcionais** | Quais metas de desempenho, segurança e acessibilidade, com número, valem para o card? |
| 5 | **Critérios de aceite (BDD)** | Quais cenários de sucesso, erro e borda precisam passar? |
| 6 | **Fora do escopo** | O que o agente **não** deve fazer neste card? |
| 7 | **Dependências** | O que precisa estar pronto antes e quais dados o card usa? |
| 8 | **Tarefas por frente** | Qual trabalho vira subtarefa, e quem pega cada uma? |
| 9 | **Definição de pronto** | Quando o card pode ser dado como entregue? |

O que vale para **todos** os cards (tecnologia, pastas, testes, acessibilidade) fica uma vez só, nos **Padrões do protótipo** do [épico](epico.md). O card não repete: aponta.

## As subtarefas

| Frente | O que costuma ter | Quem pega |
|---|---|---|
| [Dados] | Dados simulados que o card usa | Agente |
| [Regras] | Regras como funções, com testes automatizados | Agente |
| [Tela] | O que o cliente vê e usa | Agente |
| [Conferência] | Conferir a entrega nos dois eixos e registrar os desvios | Analista |

Só vira subtarefa o trabalho que o card descreve no bloco 8.

### A descrição de cada subtarefa

Cada subtarefa tem a própria descrição, curta, com só o que aquela frente precisa. O agente abre a subtarefa e tem tudo; a história fica com o resumo.

````markdown
**O que fazer:** <a tarefa, em 1 ou 2 frases>
**Regras:** <códigos RN que esta subtarefa cumpre>
**Cenários que ela prova:** <nomes dos cenários da história>
**Padrões:** <códigos PP do épico que se aplicam>
**Pronto quando:** <o que dá para ver ou rodar para saber que acabou>
````

A subtarefa [Conferência] troca "O que fazer" pelos passos de conferência dos dois eixos.

### O que o Jira faz por nós

| Recurso do Jira | Uso neste projeto |
|---|---|
| Épico como pai | Todas as histórias ficam dentro do épico "Sistema de Remarcação de Passagens" |
| Subtarefa como filha | Cada frente tem situação e responsável próprios |
| Vínculo "is blocked by" | O "Bloqueado por" vira vínculo de verdade entre as histórias, e não só texto |
| Vínculos no quadro | O quadro mostra as dependências em cada card |

## Os dois eixos da conferência

| Eixo | Pergunta |
|---|---|
| **Card** | A entrega faz o que o card pediu, cenário por cenário? |
| **Padrões** | A entrega segue os Padrões do protótipo do épico? |

Quem escreveu o código não confere a própria entrega.

## O modelo

````markdown
# <Código> · <verbo + resultado para o cliente>

| Versão | Dona | Situação | Bloqueado por | SpecGuard |
|---|---|---|---|---|
| v1 | <nome e papel> | Pronto para o agente · Em conferência · Entregue · Reaberto (v2) | <códigos ou "Nenhum"> | <veredito · nota · prontidão> |

## Contexto
<2 a 4 frases: quem usa, qual problema, link para a conversa com o negócio e para as regras>

## Objetivo
<o que o cliente consegue fazer, em 1 ou 2 frases verificáveis>

## Regras
| Código | Resumo |
|---|---|
| RN-XXX | <resumo fiel; a regra completa está no documento de regras> |

## Requisitos não funcionais
| Código | Meta |
|---|---|
| RNF-XX | <meta com número, das regras de negócio> |

## Critérios de aceite
```gherkin
# language: pt
Funcionalidade: <nome>

  Cenário: <sucesso>
    Dado <contexto com dado de teste>
    Quando <ação>
    Então <resultado observável, com o texto exato da tela quando a regra define>
```
<pelo menos 1 cenário de sucesso, 1 de erro e 1 de borda>

## Fora do escopo
- <o que este card não faz e qual card faz>

## Dependências
- **Bloqueado por:** <cards>
- **Já existe:** <o que cards anteriores criaram>
- **Dados:** <dados simulados que o card usa ou cria>

## Tarefas por frente
Cada linha vira uma subtarefa, filha desta história. Valem os Padrões do protótipo do épico.

| Subtarefa | Quem pega |
|---|---|
| [Dados] <tarefa> | Agente |
| [Regras] <tarefa> | Agente |
| [Tela] <tarefa> | Agente |
| [Conferência] Conferir os eixos Card e Padrões e registrar os desvios | Analista |

## Definição de pronto
- [ ] Todas as subtarefas concluídas
- [ ] Todos os cenários conferidos na tela
- [ ] Desvios, se houver, registrados na tabela "card × entrega × desvio"
````

> 💡 **Nota de estudo:** o bloco "Fora do escopo" é o que mais muda o resultado com um agente. Uma pessoa desenvolvedora pergunta antes de fazer a mais; o agente costuma fazer.
