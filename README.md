# Crossover · Portfólio de Projetos da Letícia Santana

Este repositório reúne estudos de caso e projetos práticos onde minhas áreas de atuação se cruzam: **Produto e Requisitos**, **Sustentação de Jornadas e QA**, **Dados, SQL e IA** e **Comunicação e Technical Writing** — aplicados a negócios digitais, criatividade e impacto social.

> 📌 **Transparência sobre dados e datas:** todos os estudos de caso deste repositório utilizam **cenários, marcas, datas e bases de dados simulados** para demonstração técnica. Nenhum dado real de empresas, clientes ou pessoas usuárias faz parte deste portfólio.

---

## Como minhas áreas se conectam

```mermaid
flowchart LR
  P(["Início: Produto & Requisitos<br/>(Discovery, BDD, Backlog)"]) --> C["Integração Crossover:<br/>Visão Ponta a Ponta"]
  Q(["Início: QA & Sustentação<br/>(Fluxos críticos, RCA, SLA)"]) --> C
  D(["Início: Dados, SQL & IA<br/>(T-SQL, Power BI, Automação)"]) --> C
  T(["Início: Comunicação & TW<br/>(DDLC, Playbooks, UX/HSM)"]) --> C
  C --> V(["Fim: Jornadas confiáveis,<br/>mensuráveis e acessíveis"])
```

> 💡 **Nota de estudo:** organizei este repositório no modelo **Docs as Code** (documentação versionada como código). Assim, cada projeto funciona ao mesmo tempo como **portfólio técnico** e como **caderno visual de consulta rápida**.

---

## Projetos neste repositório (`crossover`)

| Projeto | Domínio | O que demonstra na prática | Situação |
| :--- | :--- | :--- | :--- |
| [Sustentação da Jornada de Emissão via WhatsApp](sustentacao-jornada-emissao-whatsapp/README.md) | Pós-compra aéreo · WhatsApp Cloud API | Monitoramento proativo, matriz de severidade (`P1`–`P4`) e **SLA** (*Acordo de Nível de Serviço — prazo máximo de atendimento*) por janela de embarque, troubleshooting, **Análise de Causa Raiz (RCA)** com 5 Porquês + 5W2H, T-SQL (SQL Server), Power BI (Star Schema + DAX), QA de homologação e régua de templates **HSM** (*modelo de mensagem oficial aprovado pela Meta*) | ✅ Concluído (4 módulos) |
| [Documentações da Bytebank: Caixinhas](bytebank-documentacao-caixinhas/README.md) | Technical Writing · Banco digital fictício | Um arquivo por tipo de documentação: documentação funcional, tutorial, guia *how-to*, FAQ, plano de documentação, *troubleshooting* e *release notes* | ✅ Concluído |
| [Documentação da Bytebank com DDLC](bytebank-documentacao-ddlc/README.md) | Technical Writing · DDLC | As 6 etapas do **DDLC** (*Documentation Development Life Cycle*): planejamento, estrutura, escrita e revisão, publicação e comunicação, métricas, mais a documentação publicada | ✅ Concluído |
| [ia.post: produzir, aprovar e agendar posts](ia-post/README.md) | Produto SaaS · Instagram e LinkedIn | Regras de negócio com código (`RN-001`), requisitos com **BDD** (*Behavior-Driven Development*, critérios em Dado/Quando/Então), arquitetura C4 no Cloudflare com **ADRs** (*Architecture Decision Records*), design de produto e protótipos navegáveis | 🚧 Em andamento |
| [Do pedido ao card: requisitos para agentes de código](do-pedido-ao-card/README.md) | Turismo · Remarcação de passagem | Conversa com o negócio, regras de negócio com código (`RN-001`), épico quebrado em cards para agente de código com **BDD** e subtarefas, revisão com o SpecGuard, implementação pelo Claude Code e conferência da entrega | 🚧 Em andamento |

---

## Ecossistema completo no GitHub (`@letsprown-code`)

Projetos maiores ou diários contínuos de estudo contam com repositórios públicos dedicados:

| Repositório | Foco principal | O que você encontra lá |
| :--- | :--- | :--- |
| [SpecGuard — Revisão de requisitos com IA](https://github.com/letsprown-code/specguard) | IA First · Requisitos · LGPD | Skill que roda em qualquer IA (formato aberto Agent Skills ou arquivo único de instruções) e revisa a spec antes do time: compara com as regras de negócio da empresa, dá nota em 6 dimensões e prontidão em 10 itens, avisa sobre LGPD e segurança com fonte oficial, mapeia riscos e gera cards do Jira só de spec aprovada. Nunca inventa dado: o que falta volta como `[preencher]`. Scripts refazem a nota e procuram invenção, e outro agente confere a saída. Testado em 6 casos fictícios: 108 de 110 checagens (98%), sem nenhum valor inventado (08/12/2026). Usado de verdade em [Do pedido ao card](do-pedido-ao-card/04-specguard/README.md) e no [ia.post](ia-post/README.md). Versão 2, de dezembro de 2026 (a v1, de maio, era um app em Python com a API do Claude) |
| [Assistente de Requisitos](https://github.com/letsprown-code/assistente-de-requisitos) | Copilot Studio · RAG · BDD | Agente de IA que responde dúvidas sobre regras de negócio sem inventar informações, revisa critérios de aceite em Dado/Quando/Então e registra pendências no SharePoint via Power Automate |
| [QA Learning Journal](https://github.com/letsprown-code/qa-learning-journal) | Garantia de Qualidade · Crowdtesting | Diário prático de testes exploratórios, funcionais, segurança de dados (PII), severidade de bugs e relatórios de defeitos (Test IO, uTest Academy e Crowdtest) |

---

## Governança para Agentes de IA

Este repositório é mantido em parceria com agentes de IA sob revisão humana obrigatória:

- [Guia universal para agentes de IA (`AGENTS.md`)](AGENTS.md): regras para Claude, ChatGPT, Google Gemini/Antigravity e Cursor.
- [Instruções rápidas para Claude (`CLAUDE.md`)](CLAUDE.md): atalhos de leitura, escrita visual e governança do monorepo.

---

## Acessibilidade

Quero que qualquer pessoa consiga ler e consultar este portfólio. Por isso:

- uso linguagem simples, frases curtas em ordem direta e explico siglas na primeira ocorrência;
- organizo o conteúdo com títulos claros, listas e tabelas com cabeçalho para facilitar o uso com leitores de tela;
- descrevo fluxos visuais também em tabelas ou texto logo abaixo dos diagramas;
- nenhuma informação depende apenas de cor ou de ícone;
- todos os links descrevem exatamente o destino (sem "clique aqui").

Se encontrar qualquer barreira de leitura, abra uma *issue* neste repositório.

---

## Autora

**Letícia Santana**  
[LinkedIn (linkedin.com/in/letsantana)](https://www.linkedin.com/in/letsantana/) · [GitHub (@letsprown-code)](https://github.com/letsprown-code)
