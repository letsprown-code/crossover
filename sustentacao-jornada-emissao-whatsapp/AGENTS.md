# Governança de Agentes — Sustentação da Jornada de Emissão via WhatsApp

Este documento é a **Fonte Única da Verdade (SSOT)** para qualquer agente de IA (Google Antigravity/Gemini, Claude, ChatGPT, Cursor) atuando neste projeto. Ele consolida as restrições da Especificação Mestre, o Contrato de Dados e a divisão de responsabilidades do **Time do Jobs**.

---

## Agent Context & Constraints

* **Repo Purpose:** Portfólio de Sustentação de Jornadas Digitais (WhatsApp - Pós-Compra Aéreo).
* **Target Role:** Analista de Jornadas Digitais Sênior.
* **Primary Data Contract:** `fato_incidentes_emissao` (11 colunas estritas).
* **Language:** Português Técnico (Brasil).
* **Code Standards:** T-SQL padronizado para SQL Server; DAX otimizado para Power BI.
* **Consistency Rule:** Todo ID de chamado, código de erro e status citado na documentação deve existir na base CSV fornecida.

---

## 1. Contrato de Dados Obrigatório (`fato_incidentes_emissao`)

Todos os artefatos de SQL ([`queries-sql-server.sql`](03-dados-e-indicadores/queries-sql-server.sql)), Power BI ([`painel-indicadores-powerbi.md`](03-dados-e-indicadores/painel-indicadores-powerbi.md)), incidentes e QA devem respeitar exatamente os nomes, tipos e domínios da base [`base-incidentes-emissao.csv`](03-dados-e-indicadores/base-incidentes-emissao.csv) (`30` registros simulados, de `INC-2026-001` a `INC-2026-030`):

| Nome da Coluna | Tipo de Dado | Restrições / Valores Permitidos | Descrição |
| :--- | :--- | :--- | :--- |
| `id_chamado` | `VARCHAR(20)` | Chave Primária (`INC-2026-001` a `INC-2026-030`) | Identificador único do chamado de suporte no sistema. |
| `id_pedido` | `VARCHAR(20)` | Formato `PED-XXXXX` (`PED-98412` a `PED-98590`) | Identificador único do pedido de emissão da passagem. |
| `data_abertura` | `DATETIME` | Formato `YYYY-MM-DD HH:MM:SS` | Data e hora em que a falha foi registrada ou identificada. |
| `data_resolucao` | `DATETIME` | Formato `YYYY-MM-DD HH:MM:SS` | Data e hora do encerramento efetivo do incidente. |
| `horas_ate_embarque` | `INT` | Inteiro `>= 0` | Horas restantes para a partida do voo na abertura do chamado. |
| `severidade` | `VARCHAR(2)` | `P1`, `P2`, `P3`, `P4` | Nível de severidade atrelado à janela de embarque e impacto. |
| `etapa_falha` | `VARCHAR(30)` | `Pagamento`, `Fila_Emissao`, `Retorno_API`, `Disparo_WhatsApp` | Camada do ecossistema onde a jornada foi interrompida. |
| `codigo_erro_api` | `VARCHAR(40)` | `HTTP_504_TIMEOUT`, `ERR_CIA_AEREA_TARIFA`, `WPP_131026_UNDELIVERABLE`, `WEBHOOK_401_UNAUTHORIZED`, `NONE` | Código técnico do erro capturado na integração. |
| `status_whatsapp` | `VARCHAR(20)` | `Sent`, `Delivered`, `Read`, `Failed`, `Nao_Disparado` | Estado final da mensagem no provedor WhatsApp Cloud API. |
| `time_responsavel` | `VARCHAR(30)` | `Sustentacao_N1`, `Integracoes_API`, `Motor_Emissao`, `Atendimento_Humano` | Equipe responsável pelo diagnóstico ou resolução. |
| `sla_atingido` | `VARCHAR(3)` | `Sim`, `Nao` | Indicador de cumprimento do **SLA** (*Acordo de Nível de Serviço — prazo máximo de atendimento*: `P1 <= 1h`, `P2 <= 2h`, `P3 <= 4h`, `P4 <= 8h`). |

---

## 2. Governança Interna de Agentes (`orquestradores/jobs`)

> ⚠️ **Regra de publicação:** os nomes internos abaixo servem exclusivamente para governança de IA neste arquivo `AGENTS.md` e **não devem aparecer nos documentos públicos de conteúdo** (`README.md` e pastas `01` a `04`).

```mermaid
flowchart LR
  IN(["Início: Contrato SSOT<br/>(AGENTS.md + CSV)"]) --> H["Hamilton: Sustentação &<br/>Análise de Causa Raiz (RCA)"]
  IN --> C["Codd: Modelagem &<br/>T-SQL (SQL Server)"]
  IN --> TU["Tufte: Visualização &<br/>DAX (Power BI)"]
  IN --> HO["Hopper: QA &<br/>Technical Writing"]
  IN --> TR["Turing & Mary Wells:<br/>WhatsApp & HSM"]
  H & C & TU & HO & TR --> BR{"Revisão LGPD &<br/>Clareza (Brandeis/Hopper)?"}
  BR -->|"Aprovado"| FIM(["Fim: Entrega validada<br/>para revisão da Letícia"])
```

| Especialista Interno | Escopo Técnico | Artefatos sob responsabilidade neste projeto |
| :--- | :--- | :--- |
| **Hamilton** (`hamilton-sustentacao`) | Sustentação, SRE, Triagem e **RCA** (*Análise de Causa Raiz*) | [`fluxo-pos-compra-e-falhas.md`](01-mapeamento-jornada/fluxo-pos-compra-e-falhas.md), [`matriz-severidade-sla.md`](02-operacao-e-incidentes/matriz-severidade-sla.md), [`guia-troubleshooting-emissao.md`](02-operacao-e-incidentes/guia-troubleshooting-emissao.md) e [`rca-limbo-emissao-notificacao.md`](02-operacao-e-incidentes/rca-limbo-emissao-notificacao.md) |
| **Codd** (`codd-dados-sql`) | Modelagem Relacional e SQL Server | [`base-incidentes-emissao.csv`](03-dados-e-indicadores/base-incidentes-emissao.csv) e [`queries-sql-server.sql`](03-dados-e-indicadores/queries-sql-server.sql) |
| **Tufte** (`tufte-visualizacao`) | Analytics, Modelo Estrela e DAX | [`painel-indicadores-powerbi.md`](03-dados-e-indicadores/painel-indicadores-powerbi.md) |
| **Hopper** (`hopper-qa-documentacao`) | QA de Integrações e Technical Writing (DDLC) | [`README.md`](README.md), `AGENTS.md` e [`checklist-homologacao-fluxo.md`](04-qualidade-e-documentacao/checklist-homologacao-fluxo.md) |
| **Turing** (`turing-chatbot`) | WhatsApp Cloud API e Transbordo Humano | Arquitetura conversacional e régua de contingência em [`playbook-comunicacao-faq.md`](04-qualidade-e-documentacao/playbook-comunicacao-faq.md) |
| **Mary Wells** (`mary-wells-redatora`) | Microcopy e Mensagens Transacionais | Redação dos templates **HSM** (*modelo de mensagem oficial aprovado pela Meta*, categoria `UTILITY`) em [`playbook-comunicacao-faq.md`](04-qualidade-e-documentacao/playbook-comunicacao-faq.md) |
| **Brandeis** (`brandeis-privacidade`) | Privacidade, LGPD e Segurança de PII | Regras de mascaramento de dados em logs (`CT-08`) e diretrizes de opt-in/PII no WhatsApp |

---

## 3. Diretrizes de Technical Writing (DDLC), Diagramas e Qualidade

Toda manutenção neste diretório segue as 6 etapas do **DDLC** (*Planejamento → Estruturação → Escrita → Revisão → Publicação → Manutenção*) e seis regras inegociáveis:

1. **Clareza, vocabulário cotidiano e siglas explicadas:** use frases curtas em ordem direta (`Sujeito + Verbo + Predicado`), prefira **código localizador** (explicando `PNR — Passenger Name Record` apenas na 1ª ocorrência) e **passageiro** (explicando `PAX` na 1ª ocorrência), use **expiração da chave de acesso (token)** em vez de "apagão de token" e explique `RCA`, `SLA`, `MTTR` (*Tempo Médio de Resolução*), `HSM` e `DLQ` (*fila de segurança que guarda mensagens com erro para reenvio*) logo na 1ª ocorrência.
2. **Orientação à ação:** guias operacionais, casos de teste e FAQs trazem passos numerados começando por verbo no imperativo.
3. **Formas geométricas ISO 5807 e C4 nos diagramas Mermaid:** início e fim sempre em formato terminal/oval `(["Início/Fim: ..."])`, decisões em losango `{"..."}`, processos em retângulo `["..."]`, banco de dados em cilindro `[("SQL Server")]`, filas/robôs em borda dupla `[["..."]]` e envio/saída de mensagem em paralelogramo `[/"..."/]`, com todos os rótulos entre aspas duplas e links autoexplicativos (sem "clique aqui").
4. **Transparência sobre dados e datas simulados:** deixar explícito em títulos e aberturas que os `30` chamados e as datas (`Nov/2026`, `18/11/2026`, `23/11/2026`) são **cenários e datas simulados** para demonstração técnica.
5. **Revisão cruzada antes da entrega:** validar que métricas citadas batem exatamente com [`base-incidentes-emissao.csv`](03-dados-e-indicadores/base-incidentes-emissao.csv) (`80,00%` de SLA geral, `2,61 h` de MTTR médio, `6` pedidos no limbo em `18/11/2026` — data simulada — por `WEBHOOK_401_UNAUTHORIZED` num total de `9` registros `Nao_Disparado`) e aguardar aprovação da Letícia antes de qualquer comando Git.
