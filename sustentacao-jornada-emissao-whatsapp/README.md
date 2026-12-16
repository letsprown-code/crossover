# Sustentação da Jornada de Emissão de Passagens via WhatsApp

Estudo de caso ponta a ponta que simula a **sustentação operacional e técnica** da jornada pós-compra de passagens aéreas, acompanhando um **passageiro** (*PAX, sigla usada pelas companhias aéreas e agências de viagem para passageiro*) até a entrega do **código localizador** (*PNR — Passenger Name Record*) via **WhatsApp Business Cloud API**.  
Desenvolvido para demonstrar, na prática, as competências exigidas para **Analista de Jornadas Digitais Sênior** ([referência da vaga na BHS](https://bhs.gupy.io/jobs/12859367)): monitoramento proativo, triagem por severidade, **Análise de Causa Raiz (RCA)**, T-SQL, Power BI, QA de homologação e Technical Writing.

> 📌 **Sobre os dados e datas deste estudo de caso:** os `30` chamados de [`base-incidentes-emissao.csv`](03-dados-e-indicadores/base-incidentes-emissao.csv) (`INC-2026-001` a `INC-2026-030`, pedidos `PED-98412` a `PED-98590`, no **período simulado de Nov/2026**) são **dados e datas fictícios criados para demonstração técnica de portfólio**, inspirados em operações reais de pós-compra aéreo e nos códigos oficiais da Meta WhatsApp Cloud API. Nenhum dado de empresa ou passageiro real foi utilizado.

---

## 1. Contexto do Negócio e o Problema que Queremos Resolver

### Como funciona a operação nos bastidores (o que o cliente vê × o que realmente acontece)

Quando uma pessoa escolhe uma passagem na plataforma, **ela não sabe se a emissão será convencional (tarifa pagante) ou com milhas** — para ela, é uma compra única. Nos bastidores, porém, o pedido nasce como uma **Solicitação de Compra** sujeita à **alta volatilidade de pontuação** (*tarifa flutuante*):

1. **Oscilação em tempo real:** o voo custava, por exemplo, **`30.000 milhas`** na busca. Enquanto a pessoa preenchia os dados e pagava, a companhia aérea alterou para `55.000`, depois `40.000`, depois `31.000` milhas. Acima de `30.000`, o robô não consegue emitir naquela tentativa (`ERR_CIA_AEREA_TARIFA`).
2. **Retentativa adaptativa (*janela dinâmica de emissão*):** em vez de cancelar de imediato, o robô tenta emitir novamente em intervalos variáveis (*flexíveis*), aguardando a tarifa voltar a **`<= 30.000 milhas`**:
   - **Voo em data futura:** janela de tentativas de **até `24 horas`**.
   - **Voo no mesmo dia (`horas_ate_embarque` curto):** mesma lógica, mas com **janela reduzida** compatível com o horário do embarque.
3. **Proteção financeira caso não emita no prazo:** se a janela encerrar sem voltar ao teto de milhas, a solicitação de compra é **cancelada automaticamente** — liberando a **pré-autorização no cartão de crédito** ou fazendo a **devolução automática do Pix** (conforme regra do Banco Central para devoluções dentro de 24h).

```mermaid
flowchart TD
  INI(["Início: 🛒 Passageiro finaliza pedido<br/>(Pré-autorização no cartão ou Pix pago)"]) --> ROB[["🤖 Robô de Emissão consulta Cia Aérea<br/>(Subprocesso automatizado)"]]
  ROB --> COND{"Tarifa <= teto cotado<br/>(ex.: <= 30.000 milhas)?"}

  COND -->|"Sim (Emitiu!)"| EMIT["Gera código localizador +<br/>Captura pagamento"]
  EMIT --> ENV[/"Envia código localizador<br/>no WhatsApp"/]
  ENV --> FIM_OK(["Fim: ✅ Passageiro recebe<br/>código localizador"])

  COND -->|"Não (ex.: subiu p/ 55k → 40k)"| JAN{"Ainda dentro da janela dinâmica?<br/>(Até 24h · ou reduzida se voo hoje)"}

  JAN -->|"Sim"| RET[["🔄 Fila / Robô de Retentativa<br/>(intervalo variável)"]]
  RET --> ROB
  JAN -->|"Não (Prazo esgotado)"| CANC["Cancela Solicitação de Compra +<br/>Libera pré-autorização ou devolve Pix"]
  CANC --> FIM_CANC(["Fim: ↩️ Solicitação cancelada<br/>com aviso enviado"])

  ENV -.->|"Se chave (token) vencer (401)"| LIMBO(["Fim c/ Falha: 🚨 Limbo no WhatsApp<br/>(Bilhete emitido, cliente no escuro)"])
  ROB -.->|"Se API demorar (504)"| TOUT["🚨 Timeout 504 na API:<br/>Perde janela de tarifa <= 30k"]

  classDef terminal fill:#eff6ff,stroke:#2563eb,color:#1e3a8a,stroke-width:1.5px;
  classDef ok fill:#ecfdf5,stroke:#059669,color:#064e3b,stroke-width:1.5px;
  classDef espera fill:#fef3c7,stroke:#d97706,color:#78350f,stroke-width:1.5px;
  classDef falha fill:#fef2f2,stroke:#dc2626,color:#7f1d1d,stroke-width:1.5px;
  class INI terminal;
  class EMIT,ENV,FIM_OK ok;
  class COND,JAN,RET,CANC,FIM_CANC espera;
  class LIMBO,TOUT falha;
```

### Onde nasce a Dor Real (e o Problema que Queremos Resolver)

O conflito explode porque **o pagamento/pré-autorização é instantâneo, mas a emissão é assíncrona** — e falhas técnicas silenciosas se misturam com a janela legítima de tentativas:

| Quem sofre | A dor real na prática | Impacto direto se não resolvermos |
| :--- | :--- | :--- |
| **Passageiro** | Viu a pré-autorização no cartão ou o Pix sair da conta e não entende por que o **código localizador** não chegou no WhatsApp — principalmente quando o voo é no mesmo dia. | Pânico perto do embarque, tentativa de comprar de novo (risco de duplicidade) ou ida ao aeroporto sem saber se emitiu ou se a solicitação foi cancelada. |
| **Atendimento & Sustentação** | Sem visibilidade unificada, não sabe de cara se o pedido **(a)** ainda está na janela normal do robô, **(b)** travou por `HTTP_504_TIMEOUT`, ou **(c)** **já emitiu** e caiu no limbo do WhatsApp (`WEBHOOK_401`). | Enxurrada de chamados repetidos ("cadê minha passagem?"), triagem manual lenta e explosão do **MTTR** (*Tempo Médio de Resolução*). |
| **Negócio** | Timeouts desperdiçam momentos em que o voo baixou para `<= 30.000 milhas`, e falhas no webhook escondem tanto bilhetes já emitidos quanto avisos de cancelamento/estorno. | Estouro de **SLA** (*Acordo de Nível de Serviço — prazo máximo de atendimento*) em voos próximos (`P1`), *chargebacks* desnecessários, custo operacional alto e passivo regulatório (ANAC). |

> 🎯 **Declaração do Problema (*Problem Statement*):**  
> *Como sustentar a jornada pós-compra no WhatsApp para que a pessoa passageira nunca fique no escuro — diferenciando em tempo real o processamento legítimo da janela dinâmica (até 24h ou voo no mesmo dia) das falhas técnicas silenciosas (`504`, `401`, `131026`), priorizando quem embarca em poucas horas e comunicando cada etapa sem expor bastidores internos de milhas?*

> 💡 **Nota de estudo (*Product Sense + Vocabulário Técnico da Aviação*):** no dia a dia no Brasil, falamos sempre **código localizador** — chamado tecnicamente nos sistemas de companhias aéreas de **PNR** (*Passenger Name Record*) — e **passageiro** (abreviado na aviação como **PAX**). Já a oscilação dos pontos é chamada de **tarifa flutuante (precificação dinâmica)**, tratada com **retentativa adaptativa (*adaptive retry*) em janela dinâmica**.

---

## 2. Visão Macro da Solução e Pontos de Falha

Para atacar esse problema de ponta a ponta, mapeamos as quatro etapas técnicas pós-compra e posicionamos camadas de monitoramento SQL, homologação de QA e envio de **HSM** (*modelo de mensagem oficial aprovado pela Meta*) em cima de cada gargalo:

```mermaid
flowchart LR
  INI2(["Início: Compra realizada"]) --> GP["1. Valida Pagamento<br/>(Etapa: Pagamento)"]
  GP --> ME[["2. Fila e Motor de Emissão<br/>(Etapas: Fila_Emissao / Retorno_API)"]]
  ME --> DB[("3. SQL Server<br/>fato_incidentes_emissao")]
  DB --> WPP[/"4. Dispara mensagem HSM<br/>(Etapa: Disparo_WhatsApp)"/]
  WPP --> CL(["Fim: 5. Passageiro recebe localizador<br/>(Status: Sent / Delivered / Read)"])

  F1["⚠️ Conciliação lenta<br/>(codigo: NONE)"] -.-> GP
  F2["🚨 Timeout 504 / Tarifa<br/>(HTTP_504_TIMEOUT /<br/>ERR_CIA_AEREA_TARIFA)"] -.-> ME
  F3["🚨 Chave (token) vencida 401 /<br/>Falha entrega 131026"] -.-> WPP

  MON["🔍 Sustentação & SQL<br/>(Monitoramento + Queries)"] --> DB
  QA["✅ QA & Homologação<br/>(CT-01 a CT-08 + DLQ)"] --> WPP
  ATD["💬 Atendimento & HSM<br/>(Contingência + Transbordo)"] --> CL

  classDef terminal fill:#eff6ff,stroke:#2563eb,color:#1e3a8a,stroke-width:1.5px;
  classDef etapa fill:#eef6ff,stroke:#1d4ed8,color:#0f172a,stroke-width:1.5px;
  classDef falha fill:#fef2f2,stroke:#dc2626,color:#7f1d1d,stroke-width:1.5px;
  classDef acao fill:#ecfdf5,stroke:#059669,color:#064e3b,stroke-width:1.5px;

  class INI2,CL terminal;
  class GP,ME,DB,WPP etapa;
  class F1,F2,F3 falha;
  class MON,QA,ATD acao;
```

> 💡 **Nota de estudo:** o maior risco silencioso dessa arquitetura é o **limbo de notificação** — quando o bilhete já foi emitido e gravado no banco, mas o disparo falha por **expiração da chave de acesso (token)** (`WEBHOOK_401_UNAUTHORIZED`), deixando `status_whatsapp = 'Nao_Disparado'` sem guardar o evento em uma **DLQ** (*fila de segurança que guarda mensagens com erro para reenvio*). Sem monitoramento no banco, o time só descobre quando o cliente abre chamado perto do embarque.

---

## 3. Mapa Navegável dos 4 Módulos e Aderência à Vaga (BHS)

Cada arquivo comprova diretamente uma responsabilidade ou requisito da vaga de [Analista de Jornadas Digitais Sênior na BHS](https://bhs.gupy.io/jobs/12859367):

| Requisito / Responsabilidade na Vaga (BHS) | Módulo | Entrega que Comprova na Prática |
| :--- | :--- | :--- |
| **Sustentação e monitoramento proativo no WhatsApp** | `01 · Jornada` | [Fluxo Pós-Compra e Pontos de Falha](01-mapeamento-jornada/fluxo-pos-compra-e-falhas.md) *(Diagramas C4 Nível 1 Contexto, C4 Nível 2 Containers e Fluxograma de Execução)* |
| **Classificar severidade, SLAs e escalonar demandas** | `02 · Operação` | [Matriz de Severidade (`P1`–`P4`) e SLA](02-operacao-e-incidentes/matriz-severidade-sla.md) *(orientada por `horas_ate_embarque`)* |
| **Registrar e acompanhar bugs, incidentes e demandas (Tickets)** | `02 · Operação` | [Modelos Práticos de Tickets, Bugs e Melhorias](02-operacao-e-incidentes/modelos-tickets-e-demandas.md) *(Bug `401` + Melhoria Pix `60 min`)* |
| **Triagem inicial, evidências de APIs e troubleshooting** | `02 · Operação` | [Guia de Troubleshooting de Emissão](02-operacao-e-incidentes/guia-troubleshooting-emissao.md) *(`504`, `401`, `131026`, tarifa e fila)* |
| **Identificar recorrências, Análise de Causa Raiz (RCA) e prevenção** | `02 · Operação` | [Análise de Causa Raiz (RCA) — Limbo de Emissão e Notificação (`18/11/2026` — data simulada)](02-operacao-e-incidentes/rca-limbo-emissao-notificacao.md) *(investigação pós-incidente com 5 Porquês + 5W2H que cortou o MTTR em 50%)* |
| **SQL Server para consultas e investigações** | `03 · Dados` | [Consultas de Diagnóstico e KPIs (`.sql`)](03-dados-e-indicadores/queries-sql-server.sql) + [Base CSV / Excel (`.csv`)](03-dados-e-indicadores/base-incidentes-emissao.csv) |
| **Acompanhamento visual de indicadores (BI)** | `03 · Dados` | [Painel Interativo Web (`.html`)](03-dados-e-indicadores/painel-interativo.html) + [Especificação Star Schema & DAX](03-dados-e-indicadores/painel-indicadores-powerbi.md) |
| **Apoiar homologações e validação de correções** | `04 · Qualidade` | [Checklist de Homologação do Fluxo](04-qualidade-e-documentacao/checklist-homologacao-fluxo.md) *(`CT-01` a `CT-08`, idempotência e LGPD)* |
| **Criar e manter documentação, FAQs e procedimentos** | `04 · Qualidade` | [Playbook de Comunicação Proativa e FAQ](04-qualidade-e-documentacao/playbook-comunicacao-faq.md) + [Governança (`AGENTS.md`)](AGENTS.md) |

---

## 4. Painel de Indicadores Espelhado no GitHub (`Nov/2026` — período simulado)

O painel abaixo é gerado automaticamente a partir de [`base-incidentes-emissao.csv`](03-dados-e-indicadores/base-incidentes-emissao.csv) pelo script [`gerar_painel_bi.py`](03-dados-e-indicadores/gerar_painel_bi.py) — sem exigir instalação de software proprietário — e conta também com a versão clicável com filtros em [`painel-interativo.html`](03-dados-e-indicadores/painel-interativo.html):

![Painel Executivo e Operacional — Sustentação WhatsApp](03-dados-e-indicadores/imagens/painel-resumo-bi.svg)

### Resumo por Severidade e Janela de Embarque (`Nov/2026` — dados simulados)

| Severidade | Critério (`horas_ate_embarque`) | Meta de SLA | Volume | MTTR Médio | Compliance de SLA |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`P1` — Crítica** | Até `6h` para o voo | `<= 1h` | `8` | `0,95 h` | `62,50%` (`5 Sim` / `3 Nao`) |
| **`P2` — Alta** | De `7h` a `24h` | `<= 2h` | `9` | `1,74 h` | `88,89%` (`8 Sim` / `1 Nao`) |
| **`P3` — Média** | De `25h` a `72h` | `<= 4h` | `7` | `3,08 h` | `85,71%` (`6 Sim` / `1 Nao`) |
| **`P4` — Baixa** | Acima de `72h` | `<= 8h` | `6` | `5,57 h` | `83,33%` (`5 Sim` / `1 Nao`) |
| **Total Geral** | **Todas as janelas** | **Meta >= 95%** | **`30`** | **`2,61 h`** | **`80,00%` (`24 Sim` / `6 Nao`)** |

---

## 5. Como Ler este Projeto em 5 Minutos

- **Se você é pessoa recrutadora ou gestora de Sustentação/Produto:**
  1. Leia o contexto de negócio (retentativa em milhas, Pix de 60 min e limbo) na [Seção 1 deste README](#1-contexto-do-negócio-e-o-problema-que-queremos-resolver) e os diagramas C4 em [Fluxo Pós-Compra e Pontos de Falha](01-mapeamento-jornada/fluxo-pos-compra-e-falhas.md) (1 min).
  2. Confira como investigamos a raiz de um incidente simulado sem só "apagar incêndio" em [Análise de Causa Raiz (RCA) — Limbo de Emissão e Notificação](02-operacao-e-incidentes/rca-limbo-emissao-notificacao.md) e os cards prontos em [Modelos de Tickets e Demandas](02-operacao-e-incidentes/modelos-tickets-e-demandas.md) (2 min).
  3. Revise as queries em [Consultas SQL Server](03-dados-e-indicadores/queries-sql-server.sql) e filtre os dados em [Painel Interativo Web](03-dados-e-indicadores/painel-interativo.html) (1 min).
  4. Feche com a prevenção em [Checklist de Homologação](04-qualidade-e-documentacao/checklist-homologacao-fluxo.md) e [Playbook de Comunicação e FAQ](04-qualidade-e-documentacao/playbook-comunicacao-faq.md) (1 min).
- **Se você está usando este repositório para estudo técnico:** siga a numeração das pastas (`01` → `04`) e leia os blocos `> 💡 **Nota de estudo:**` distribuídos em cada documento.

---

## 6. Como Reproduzir o Banco SQL e o Painel Interativo

1. **No SQL Server (SSMS, Azure Data Studio ou Docker `mcr.microsoft.com/mssql/server`):**
   - Execute o script [`03-dados-e-indicadores/queries-sql-server.sql`](03-dados-e-indicadores/queries-sql-server.sql) (que já traz o `CREATE TABLE` com `CHECK CONSTRAINTS`, o `BULK INSERT` do CSV e as 5 consultas operacionais comentadas).
2. **No Navegador / GitHub Pages (sem precisar instalar Power BI):**
   - Abra o [painel interativo de indicadores no navegador](https://letsprown-code.github.io/crossover/sustentacao-jornada-emissao-whatsapp/03-dados-e-indicadores/painel-interativo.html) para filtrar dinamicamente os 30 chamados; se alterar o CSV, rode `python3 03-dados-e-indicadores/gerar_painel_bi.py` para atualizar o `.svg` e o `.html`.
   - Caso queira conectar no Power BI Desktop (Windows), o modelo Star Schema e as medidas DAX seguem documentados em [`03-dados-e-indicadores/painel-indicadores-powerbi.md`](03-dados-e-indicadores/painel-indicadores-powerbi.md).

---

## Acessibilidade e Autoria

Documentação escrita em linguagem clara, com tabelas estruturadas por cabeçalho, links descritivos e informações que nunca dependem apenas de cor (veja a política completa no [README da raiz do repositório `crossover`](../README.md#acessibilidade)).

**Autora:** Letícia Santana · [LinkedIn (linkedin.com/in/letsantana)](https://www.linkedin.com/in/letsantana/) · [GitHub (@letsprown-code)](https://github.com/letsprown-code)
