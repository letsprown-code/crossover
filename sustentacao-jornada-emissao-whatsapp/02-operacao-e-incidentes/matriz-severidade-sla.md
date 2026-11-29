# Matriz de Severidade, Risco e Acordos de Nível de Serviço (SLA)

Este documento define as regras de priorização de chamados (`P1` a `P4`), os tempos máximos de resposta e contorno e o roteamento entre equipes com base nas horas restantes até o voo.

| Seção / Diagrama | Pergunta que responde |
| :--- | :--- |
| [Matriz de Severidade e SLAs](#1-matriz-de-severidade--janela-de-embarque--slas) | Qual prioridade atribuir conforme `horas_ate_embarque` e qual o prazo máximo de resolução? |
| [Matriz de Risco Operacional](#2-matriz-de-risco-visual--janela-de-embarque--abrangência) | Como combinar a proximidade do embarque com o volume de clientes afetados? |
| [Fluxograma de Escalonamento](#3-fluxograma-de-triagem-e-escalonamento) | Qual `time_responsavel` assume cada falha e quando acionar fornecedores externos? |
| [Retrato Operacional (Base CSV)](#4-retrato-operacional-da-base-simulada-30-chamados) | Como os 30 chamados performaram em MTTR e SLA — e por que a `P1` fechou em `62,50%`? |

---

## 1. Matriz de Severidade × Janela de Embarque × SLAs

Na sustentação aérea, a severidade é ditada prioritariamente pela coluna `horas_ate_embarque` no instante de abertura do incidente (`data_abertura`).

| Severidade | Critério objetivo (`horas_ate_embarque` ou escopo) | Impacto no passageiro e no negócio | SLA de 1ª Resposta | SLA de Resolução / Contorno |
| :---: | :--- | :--- | :---: | :---: |
| **P1** *(Crítica)* | `<= 6h` até o embarque *(ou queda sistêmica massiva)* | Risco imediato de *no-show* no balcão do aeroporto, recompra emergencial e passivo regulatório (ANAC). | **15 min** | **1h (60 min)** |
| **P2** *(Alta)* | `7 a 24h` até o embarque | Janela de check-in aberta; alta ansiedade do viajante e forte geração de chamados duplicados no atendimento. | **30 min** | **2h (120 min)** |
| **P3** *(Média)* | `25 a 72h` até o embarque | Viagem próxima, mas com folga operacional para reprocessamento assíncrono de fila ou ajuste tarifário. | **1h (60 min)** | **4h (240 min)** |
| **P4** *(Baixa)* | `> 72h` até o embarque | Sem urgência imediata de embarque; falha isolada tratada no fluxo padrão da equipe responsável. | **2h (120 min)** | **8h (480 min)** |

> 💡 **Nota de estudo — Por que `horas_ate_embarque` governa a severidade no turismo aéreo?**
> Em um e-commerce varejista comum, um único cliente sem notificação no WhatsApp seria classificado como `P4`. Na aviação, porém, um passageiro a `3 horas` da decolagem (`INC-2026-009` ou `INC-2026-026`) já está a caminho do aeroporto: sem o localizador (PNR), o incidente individual tem impacto crítico irreversível e exige tratamento `P1`.

---

## 2. Matriz de Risco Visual — Janela de Embarque × Abrangência

Quando uma falha afeta múltiplos pedidos simultaneamente (como a expiração da chave de acesso `WEBHOOK_401_UNAUTHORIZED` em `18/11/2026` — data simulada), a triagem cruza a janela do voo com a abrangência técnica:

| Janela até o embarque | Falha isolada (1 pedido) | Degradação parcial (Fila lenta / Cia específica) | Queda sistêmica de canal (Ex.: Token 401 geral) |
| :--- | :---: | :---: | :---: |
| **Embarque imediato (`<= 6h`)** | 🔴 **P1** | 🔴 **P1** | 🔴 **P1 (War Room)** |
| **Check-in aberto (`7 a 24h`)** | 🟠 **P2** | 🟠 **P2** | 🔴 **P1 (Contenção) / 🟠 P2 (Fila)** |
| **Curto prazo (`25 a 72h`)** | 🟡 **P3** | 🟠 **P2** | 🟡 **P3 (Drenagem ordenada)** |
| **Programado (`> 72h`)** | 🟢 **P4** | 🟡 **P3** | 🟢 **P4 (Drenagem em lote)** |

**Regra de desempate na fila de reprocessamento:** após restaurar uma integração sistêmica, a drenagem dos pedidos retidos deve ser ordenada de forma crescente por `horas_ate_embarque` (`ORDER BY horas_ate_embarque ASC`), garantindo que `P1` e `P2` recebam o bilhete primeiro.

---

## 3. Fluxograma de Triagem e Escalonamento

```mermaid
flowchart TD
    alerta(["🚨 Alerta Proativo ou<br/>Chamado Recebido"]) --> triagem["<b>Sustentacao_N1</b><br/>Calcula horas_ate_embarque<br/>e classifica severidade (P1 a P4)"]

    triagem --> etapa{"Qual a camada e<br/>código da falha?"}

    etapa -- "Pagamento ou Fila_Emissao<br/>com codigo_erro_api = NONE" --> n1["<b>Sustentacao_N1</b><br/>Destrava conciliação ou<br/>escala workers da fila"]
    etapa -- "Retorno_API ou Fila_Emissao<br/>504 Timeout / Erro Tarifa" --> motor["<b>Motor_Emissao</b><br/>Valida idempotência no GDS<br/>e reprocessa emissão"]
    etapa -- "Disparo_WhatsApp<br/>WEBHOOK_401_UNAUTHORIZED" --> api["<b>Integracoes_API</b><br/>Renova token no Cofre<br/>e reenvia lote do limbo"]
    etapa -- "Disparo_WhatsApp<br/>WPP_131026_UNDELIVERABLE" --> humano["<b>Atendimento_Humano</b><br/>Envia PNR por contingência<br/>(E-mail / SMS / Telefone)"]

    motor -. "Timeout > 15 min ou erro GDS" .-> cia["Provedor Externo:<br/>Suporte API Cia Aérea"]
    api -. "Instabilidade na Cloud API" .-> meta["Provedor Externo:<br/>Suporte Meta / BSP WhatsApp"]

    classDef entrada fill:#eff6ff,stroke:#2563eb,color:#1e3a8a
    classDef decisao fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef time fill:#d1fae5,stroke:#059669,stroke-width:2px,color:#064e3b
    classDef terceiro fill:#e5e7eb,stroke:#6b7280,stroke-dasharray:4 3,color:#111827

    class alerta,triagem entrada
    class etapa decisao
    class n1,motor,api,humano time
    class cia,meta terceiro
```

**Legenda:** 🟦 azul = recepção e classificação inicial · 🟨 amarelo = ponto de decisão técnica · 🟩 verde = `time_responsavel` interno · ⬜ cinza tracejado = escalonamento a fornecedor terceiro.

### Escopo de Atuação por `time_responsavel`

| `time_responsavel` | Escopo técnico de atuação | Chamados na base (`30`) |
| :--- | :--- | :---: |
| `Sustentacao_N1` | Monitoramento, triagem inicial e destravamento de lentidão sem erro de API (`NONE` em `Pagamento` e `Fila_Emissao`). | **7** |
| `Motor_Emissao` | Tratamento de `HTTP_504_TIMEOUT` e `ERR_CIA_AEREA_TARIFA` junto ao conector das companhias aéreas (`Retorno_API` e `Fila_Emissao`). | **10** |
| `Integracoes_API` | Gestão de credenciais, webhooks, cofre de segredos e falhas `WEBHOOK_401_UNAUTHORIZED` em `Disparo_WhatsApp`. | **7** |
| `Atendimento_Humano` | Transbordo ativo multicanal quando o WhatsApp do passageiro recusa entrega (`WPP_131026_UNDELIVERABLE` / `Failed`). | **6** |

---

## 4. Retrato Operacional da Base Simulada (30 Chamados)

A tabela abaixo consolida o desempenho real medido em [`base-incidentes-emissao.csv`](../03-dados-e-indicadores/base-incidentes-emissao.csv), cruzando as metas desta matriz com os tempos efetivos entre `data_abertura` e `data_resolucao`:

| Severidade | Regra (`horas_ate_embarque`) | Meta de SLA | Volume | MTTR Médio | SLA Atingido (`%`) | Placar (`Sim` / `Nao`) | Chamados fora do SLA (`sla_atingido = 'Nao'`) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **P1** | `<= 6h` | `60 min (1h)` | **8** | **0,95 h** *(56,9 min)* | **62,50%** | `5 Sim` / `3 Nao` | `INC-2026-005` *(75 min)*, `INC-2026-016` *(84 min)*, `INC-2026-017` *(84 min)* |
| **P2** | `7 a 24h` | `120 min (2h)` | **9** | **1,74 h** *(104,2 min)* | **88,89%** | `8 Sim` / `1 Nao` | `INC-2026-010` *(160 min)* |
| **P3** | `25 a 72h` | `240 min (4h)` | **7** | **3,08 h** *(185,0 min)* | **85,71%** | `6 Sim` / `1 Nao` | `INC-2026-013` *(290 min)* |
| **P4** | `> 72h` | `480 min (8h)` | **6** | **5,57 h** *(334,5 min)* | **83,33%** | `5 Sim` / `1 Nao` | `INC-2026-025` *(540 min)* |
| **Total** | **Todas as faixas** | — | **30** | **2,61 h** *(156,5 min)* | **80,00%** | **`24 Sim` / `6 Nao`** | **6 violações totais no mês** |

### Por que o cumprimento de SLA da `P1` ficou em `62,50%`?

- **Detecção tardia no incidente de Limbo (2 das 3 quebras P1):** em `18/11/2026`, `INC-2026-016` e `INC-2026-017` levaram `84 min` porque não havia alerta proativo para `WEBHOOK_401_UNAUTHORIZED`; a equipe só descobriu o problema quando os passageiros acionaram o suporte humano.
- **Timeout externo em horário de pico matinal (1 das 3 quebras P1):** em `05/11/2026`, o chamado `INC-2026-005` (`HTTP_504_TIMEOUT` na cia aérea) consumiu `75 min` até a confirmação segura de não duplicidade no GDS.
- **Recuperação comprovada após o RCA:** quando o erro `401` voltou a ocorrer em `23/11/2026` (`INC-2026-026`, voo em `3h`), o novo alerta permitiu resolver o chamado `P1` em **`42 min`** (`sla_atingido = 'Sim'`). Veja o detalhamento em [`rca-limbo-emissao-notificacao.md`](./rca-limbo-emissao-notificacao.md).
