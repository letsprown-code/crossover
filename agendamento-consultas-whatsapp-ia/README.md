# Agendamento de Consultas pelo WhatsApp com IA

> 🚧 **Situação: planejamento.** Este arquivo registra o plano do estudo de caso. O conteúdo de cada módulo será escrito nas próximas etapas.

> 📌 **Transparência sobre dados e datas:** este estudo de caso usa uma **operadora de saúde fictícia**, com pessoas, consultas, datas e números **simulados** para demonstração técnica. Nenhum dado real de empresas, clientes, pacientes ou profissionais de saúde faz parte deste projeto.

---

## Objetivo

Mostrar, de ponta a ponta, como pensar e evoluir um **chatbot de atendimento com IA** no WhatsApp para que clientes de uma operadora de saúde consigam **marcar, remarcar e cancelar consultas** sem depender de atendimento humano.

---

## O que o estudo de caso vai demonstrar

| Frente | O que entra |
| :--- | :--- |
| **Visão de produto** | Problema, público, hipóteses e um roadmap em três horizontes: **Agora**, **Próximo** e **Depois**. |
| **Jornada de agendamento** | Fluxos de marcar, remarcar e cancelar consulta, incluindo exceções e o momento de transferir para atendimento humano. |
| **Indicadores** | Taxa de resolução sem atendimento humano, taxa de transbordo (*transferência para atendimento humano*), conversão do agendamento e satisfação do cliente. As metas ficam marcadas como **`[validar]`**. |
| **IA e LLM** | Em que pontos a IA generativa (**LLM**, *Large Language Model — modelo de linguagem de grande escala*) ajuda no fluxo e em quais pontos ela **não** deve decidir sozinha. |
| **Privacidade (LGPD)** | Cuidados com dados de saúde, que são **dado pessoal sensível** pela LGPD (*Lei Geral de Proteção de Dados*). |

> 💡 **Nota de estudo:** dado referente à saúde é dado pessoal sensível (Lei 13.709/2018, art. 5º, II) e tem regras próprias de tratamento (art. 11). Fonte oficial: [texto da Lei 13.709/2018 no Planalto](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm).

---

## Plano inicial dos módulos `[validar]`

| Módulo | Conteúdo previsto |
| :--- | :--- |
| `01-discovery-e-estrategia` | Problema, público, hipóteses, proposta de valor e roadmap Agora / Próximo / Depois. |
| `02-jornada-e-fluxos-conversacionais` | Jornada do cliente e fluxogramas de marcar, remarcar e cancelar, com regras de negócio e critérios de aceite em BDD (*Behavior-Driven Development*, cenários em Dado/Quando/Então). |
| `03-ia-e-privacidade` | Papel da IA generativa no fluxo, limites, respostas de segurança e cuidados de LGPD. |
| `04-indicadores-e-melhoria-continua` | Painel de indicadores com dados simulados e o ciclo de melhoria contínua. |

**Complemento opcional:** protótipo navegável do fluxo de agendamento em Microsoft Copilot Studio, com dados fictícios.

---

## Fluxo de alto nível (rascunho)

```mermaid
flowchart LR
  A(["Início: Cliente chama no WhatsApp"]) --> B[/"Bot pergunta o que a pessoa precisa"/]
  B --> C{"Marcar, remarcar<br/>ou cancelar?"}
  C -->|"Marcar"| D["Oferece especialidade, local e horário"]
  C -->|"Remarcar"| E["Localiza a consulta e oferece novos horários"]
  C -->|"Cancelar"| F["Localiza a consulta e confirma o cancelamento"]
  D --> G{"Resolveu sem<br/>atendimento humano?"}
  E --> G
  F --> G
  G -->|"Sim"| H[/"Envia a confirmação"/]
  G -->|"Não"| I[["Transfere para atendimento humano"]]
  H --> J(["Fim: Consulta resolvida"])
  I --> J
```

**Descrição do fluxo:** a pessoa chama no WhatsApp e escolhe entre marcar, remarcar ou cancelar uma consulta. O bot conduz cada caminho. Se o caso for resolvido, ele envia a confirmação. Se não for, ele transfere para atendimento humano.

---

## Autora

**Letícia Santana**  
[LinkedIn (linkedin.com/in/letsantana)](https://www.linkedin.com/in/letsantana/) · [GitHub (@letsprown-code)](https://github.com/letsprown-code)
