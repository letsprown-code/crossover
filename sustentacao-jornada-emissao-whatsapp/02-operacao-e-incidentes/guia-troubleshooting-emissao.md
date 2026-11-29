# Guia Operacional de Troubleshooting — Emissão e Disparo WhatsApp

Runbook prático para analistas de sustentação diagnosticarem falhas em até **3 minutos**, aplicarem contorno seguro sem duplicar bilhetes e acionarem o time correto.

| Seção / Cenário | Pergunta que responde |
| :--- | :--- |
| [Árvore de Decisão Rápida](#1-árvore-de-decisão-rápida-primeiros-3-minutos) | O bilhete já foi emitido ou travou antes? Qual playbook seguir agora? |
| [Cenário 1: `WEBHOOK_401_UNAUTHORIZED`](#2-cenário-1--limbo-de-autenticação-webhook_401_unauthorized) | Como tirar pedidos com PNR já gravado do "limbo" de autenticação? |
| [Cenário 2: `HTTP_504_TIMEOUT`](#3-cenário-2--timeout-na-companhia-aérea-http_504_timeout) | Como reprocessar emissões sem risco de *double booking* no GDS? |
| [Cenário 3: `ERR_CIA_AEREA_TARIFA`](#4-cenário-3--divergência-tarifária-err_cia_aerea_tarifa) | Como tratar mudança de tarifa entre o checkout e a confirmação na cia aérea? |
| [Cenário 4: `WPP_131026_UNDELIVERABLE`](#5-cenário-4--mensagem-não-entregável-wpp_131026_undeliverable) | Como entregar o localizador quando o WhatsApp do passageiro recusa o HSM? |
| [Cenário 5: `NONE` (`Pagamento` / `Fila_Emissao`)](#6-cenário-5--latência-interna-sem-erro-de-api-none) | Como destravar conciliação lenta ou acúmulo de fila interna? |

---

## 1. Árvore de Decisão Rápida (Primeiros 3 Minutos)

```mermaid
flowchart TD
    inicio(["🚨 Alerta ou Chamado Aberto"]) --> sql["1. Consultar pedido no SQL Server:<br/>O localizador (PNR) já existe?"]

    sql -- "SIM (Bilhete já emitido)" --> pos{"Qual codigo_erro_api e<br/>status_whatsapp?"}
    sql -- "NÃO (Sem PNR gravado)" --> pre{"Qual codigo_erro_api ou<br/>etapa_falha?"}

    pos -- "WEBHOOK_401_UNAUTHORIZED<br/>(Nao_Disparado)" --> c1["Ir para Cenário 1:<br/>Limbo de Webhook<br/>(Integracoes_API)"]
    pos -- "WPP_131026_UNDELIVERABLE<br/>(Failed)" --> c4["Ir para Cenário 4:<br/>Contingência Multicanal<br/>(Atendimento_Humano)"]

    pre -- "HTTP_504_TIMEOUT<br/>(Retorno_API / Fila_Emissao)" --> c2["Ir para Cenário 2:<br/>Timeout Cia Aérea<br/>(Motor_Emissao)"]
    pre -- "ERR_CIA_AEREA_TARIFA<br/>(Retorno_API)" --> c3["Ir para Cenário 3:<br/>Divergência Tarifária<br/>(Motor_Emissao)"]
    pre -- "NONE<br/>(Pagamento / Fila_Emissao)" --> c5["Ir para Cenário 5:<br/>Destravamento de Fila<br/>(Sustentacao_N1)"]

    classDef inicioNode fill:#eff6ff,stroke:#2563eb,color:#1e3a8a
    classDef decisao fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef acaoCritica fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef acaoPadrao fill:#d1fae5,stroke:#059669,color:#064e3b

    class inicio,sql inicioNode
    class pos,pre decisao
    class c1,c2,c3 acaoCritica
    class c4,c5 acaoPadrao
```

**Legenda:** 🟦 azul = verificação inicial no banco · 🟨 amarelo = bifurcação diagnóstica · 🟥 vermelho = contenção técnica de API/GDS · 🟩 verde = contorno operacional ou multicanal.

> 💡 **Nota de estudo — Redação orientada à tarefa (Technical Writing / DDLC):**
> Sob pressão de um SLA `P1` (`15 min` para 1ª resposta), o analista não pode ler parágrafos longos. Por isso, todos os cenários seguem o padrão fixo **Problema → Diagnóstico → Ação de contorno → Escalonamento → Onde saber mais**, iniciando instruções com verbos no imperativo e respeitando o mascaramento de dados pessoais (LGPD) nos logs.

---

## 2. Cenário 1 — Limbo de Autenticação (`WEBHOOK_401_UNAUTHORIZED`)

| `etapa_falha` | `codigo_erro_api` | `status_whatsapp` típico | `time_responsavel` | Exemplos na base CSV (`7` casos) |
| :--- | :--- | :--- | :--- | :--- |
| `Disparo_WhatsApp` | `WEBHOOK_401_UNAUTHORIZED` | `Nao_Disparado` (`6`) / `Delivered` (`1`) | `Integracoes_API` | `INC-2026-016` a `INC-2026-021`, `INC-2026-026` |

- **Problema:** O bilhete já foi emitido na companhia aérea e gravado no banco, mas o disparador de mensagens recebeu `HTTP 401 Unauthorized` por token Bearer expirado ou inválido.
- **Diagnóstico passo a passo:**
  1. Execute a **Consulta 1B** de [`queries-sql-server.sql`](../03-dados-e-indicadores/queries-sql-server.sql) para listar os pedidos no limbo ordenados por risco de embarque:
     ```sql
     SELECT id_chamado, id_pedido, horas_ate_embarque, severidade, codigo_erro_api
     FROM dbo.fato_incidentes_emissao
     WHERE etapa_falha = 'Disparo_WhatsApp' AND status_whatsapp = 'Nao_Disparado'
     ORDER BY horas_ate_embarque ASC, data_abertura ASC;
     ```
  2. Inspecione os logs do receptor/disparador de webhook e confirme o retorno `HTTP 401` no header `Authorization: Bearer ***` (sem expor o segredo em texto plano).
- **Ação de contorno imediata:**
  1. **Não reemita a passagem** — o PNR já é válido.
  2. Para voos `P1` (`horas_ate_embarque <= 6`), acione imediatamente o envio de contingência com o localizador já existente conforme [`playbook-comunicacao-faq.md`](../04-qualidade-e-documentacao/playbook-comunicacao-faq.md).
  3. Rotacione o token no Cofre de Segredos e reenvie a fila retida ordenando por `horas_ate_embarque ASC`.
- **Time de escalonamento:** `Integracoes_API` (SLA `P1`: resposta em `15 min`, contorno em `60 min`).
- **Onde saber mais:** [RCA completo do incidente de 18/11](./rca-limbo-emissao-notificacao.md) · [Checklist de Homologação (`CT-05` / `CT-08`)](../04-qualidade-e-documentacao/checklist-homologacao-fluxo.md).

---

## 3. Cenário 2 — Timeout na Companhia Aérea (`HTTP_504_TIMEOUT`)

| `etapa_falha` | `codigo_erro_api` | `status_whatsapp` típico | `time_responsavel` | Exemplos na base CSV (`6` casos) |
| :--- | :--- | :--- | :--- | :--- |
| `Retorno_API` (`4`) / `Fila_Emissao` (`2`) | `HTTP_504_TIMEOUT` | `Nao_Disparado` (`3`), `Sent`, `Delivered`, `Read` | `Motor_Emissao` | `INC-2026-001`, `INC-2026-005`, `INC-2026-010`, `INC-2026-013`, `INC-2026-022`, `INC-2026-027` |

- **Problema:** O `Motor_Emissao` ou worker da fila solicitou a emissão à API da companhia aérea e não obteve o PNR dentro da janela de timeout estipulada.
- **Diagnóstico passo a passo:**
  1. Execute a **Consulta 1A** e a **Consulta 3** de [`queries-sql-server.sql`](../03-dados-e-indicadores/queries-sql-server.sql) filtrando `codigo_erro_api = 'HTTP_504_TIMEOUT'`.
  2. Consulte o endpoint de idempotência (`GET /booking/{id_pedido}`) no conector da companhia aérea para verificar se a reserva chegou a ser criada do lado externo antes da queda de conexão.
- **Ação de contorno imediata:**
  1. **Se o PNR já existir no GDS:** sincronize o código no `SQL Server` e dispare o template HSM de confirmação.
  2. **Se o PNR não existir no GDS:** dispare o template HSM informativo de processamento em andamento ([`playbook-comunicacao-faq.md`](../04-qualidade-e-documentacao/playbook-comunicacao-faq.md)) e reenfileire com chave de idempotência ativa.
- **Time de escalonamento:** `Motor_Emissao` (se a indisponibilidade externa persistir por `> 15 min`, abrir chamado crítico no suporte da companhia aérea/GDS).
- **Onde saber mais:** [Fluxo Pós-Compra — Ramificação 1](../01-mapeamento-jornada/fluxo-pos-compra-e-falhas.md#3-diagrama-de-sequência--fluxo-feliz-vs-3-ramificações-críticas) · [Matriz de Severidade e SLA](./matriz-severidade-sla.md).

---

## 4. Cenário 3 — Oscilação Tarifária / Pontuação em Milhas (`ERR_CIA_AEREA_TARIFA`)

| `etapa_falha` | `codigo_erro_api` | `status_whatsapp` típico | `time_responsavel` | Exemplos na base CSV (`4` casos) |
| :--- | :--- | :--- | :--- | :--- |
| `Retorno_API` | `ERR_CIA_AEREA_TARIFA` | `Sent`, `Read`, `Delivered` *(após resolução)* | `Motor_Emissao` | `INC-2026-006`, `INC-2026-012`, `INC-2026-024`, `INC-2026-028` |

- **Problema:** Na emissão em milhas (transparente para o passageiro) ou convencional, a tarifa subiu entre o checkout e a tentativa do robô (ex.: cotada a `30.000 milhas`, oscilou para `55.000` → `40.000` → `31.000`). O robô entra em **retentativa adaptativa** (intervalos variáveis por **até `24h`**, ou **janela reduzida** se o voo for no mesmo dia), mas abre incidente quando a retentativa trava ou exige decisão próxima ao embarque.
- **Diagnóstico passo a passo:**
  1. Consulte o pedido em `dbo.fato_incidentes_emissao` (`codigo_erro_api = 'ERR_CIA_AEREA_TARIFA'`) para verificar `horas_ate_embarque`, `severidade` e há quanto tempo a solicitação de compra está aberta.
  2. Nos logs do `Motor_Emissao`, confira o teto cotado (ex.: `30.000 milhas`) vs. última pontuação retornada pela companhia aérea e valide se o agendamento flexível do robô continua ativo dentro da janela permitida.
- **Ação de contorno imediata:**
  1. **Se ainda estiver dentro da janela dinâmica** (até `24h`, ou janela curta de voo no mesmo dia): mantenha o ciclo de retentativas ativo aguardando retorno a `<= teto` (ou aplique absorção comercial se autorizada para `P1`/`P2`) e garanta que o cliente recebeu o HSM de *"solicitação em processamento"* (**nunca mencione milhas ou robô ao passageiro**).
  2. **Se esgotar o tempo limite das tentativas sem voltar ao teto:** confirme o **cancelamento automático da solicitação de compra**, valide a liberação da **pré-autorização no cartão** ou a **devolução automática do Pix** (regra do Banco Central dentro de 24h) e dispare imediatamente o aviso transacional ao cliente.
- **Time de escalonamento:** `Motor_Emissao` (com apoio da mesa emissora em voos no mesmo dia).
- **Onde saber mais:** [Playbook de Comunicação Proativa e FAQ](../04-qualidade-e-documentacao/playbook-comunicacao-faq.md) · [Consultas SQL Server (`Consulta 3`)](../03-dados-e-indicadores/queries-sql-server.sql).

---

## 5. Cenário 4 — Mensagem Não Entregável (`WPP_131026_UNDELIVERABLE`)

| `etapa_falha` | `codigo_erro_api` | `status_whatsapp` típico | `time_responsavel` | Exemplos na base CSV (`6` casos) |
| :--- | :--- | :--- | :--- | :--- |
| `Disparo_WhatsApp` | `WPP_131026_UNDELIVERABLE` | `Failed` (`6` de `6`) | `Atendimento_Humano` | `INC-2026-002`, `INC-2026-007`, `INC-2026-009`, `INC-2026-014`, `INC-2026-023`, `INC-2026-029` |

- **Problema:** A API da Meta aceitou a requisição inicial, mas retornou webhook assíncrono com código `131026` (*Message Undeliverable*): telefone sem conta WhatsApp ativa, número incorreto, bloqueio pelo cliente ou versão antiga do app.
- **Diagnóstico passo a passo:**
  1. Filtre no `SQL Server` registros com `codigo_erro_api = 'WPP_131026_UNDELIVERABLE'` e `status_whatsapp = 'Failed'`.
  2. Valide o formato DDI + DDD (`E.164`) do telefone mascarado nos logs de envio (não force retentativas em loop no WhatsApp para proteger o *Quality Rating* da WABA na Meta).
- **Ação de contorno imediata:**
  1. Acione o *fallback* imediato enviando o e-ticket e o PNR por **e-mail e SMS** cadastrados no pedido.
  2. Em chamados `P1` como `INC-2026-009` (`horas_ate_embarque = 3`), realize contato telefônico ativo para confirmar o recebimento antes do deslocamento ao aeroporto.
- **Time de escalonamento:** `Atendimento_Humano`.
- **Onde saber mais:** [Playbook de Comunicação e Transbordo](../04-qualidade-e-documentacao/playbook-comunicacao-faq.md) · [Matriz de Severidade](./matriz-severidade-sla.md).

---

## 6. Cenário 5 — Latência em Pré-Autorização / Pix ou Fila Interna (`NONE`)

| `etapa_falha` | `codigo_erro_api` | `status_whatsapp` típico | `time_responsavel` | Exemplos na base CSV (`7` casos) |
| :--- | :--- | :--- | :--- | :--- |
| `Fila_Emissao` (`4`) / `Pagamento` (`3`) | `NONE` | `Delivered` (`3`), `Read` (`3`), `Sent` (`1`) | `Sustentacao_N1` | `INC-2026-003`, `INC-2026-004`, `INC-2026-008`, `INC-2026-011`, `INC-2026-015`, `INC-2026-025`, `INC-2026-030` |

- **Problema:** O pedido acumula atraso na confirmação da **pré-autorização do cartão / liquidação do Pix** (`Pagamento`) — ou na devolução automática após cancelamento por fim de janela — ou sofre retenção na fila interna (`Fila_Emissao`), sem erro HTTP externo (`codigo_erro_api = 'NONE'`).
- **Diagnóstico passo a passo:**
  1. Verifique no `SQL Server` se o callback da pré-autorização (cartão) ou do Pix já chegou do gateway (atenção a finais de semana, como `INC-2026-025`) ou se há estorno pendente após expiração de solicitação de compra.
  2. Confira o *consumer lag* dos workers de `Fila_Emissao` e se há pedidos `P1` (voo no mesmo dia, como `INC-2026-015` com `2h` até o embarque) retidos atrás de lotes `P4`.
- **Ação de contorno imediata:**
  1. Para `Pagamento`: execute a consulta ativa (*polling* de conciliação) no gateway para destravar a pré-autorização/Pix ou auditar a devolução automática do Pix (regra de 24h do Banco Central).
  2. Para `Fila_Emissao`: promova pedidos com `horas_ate_embarque <= 6` para a fila prioritária e escale instâncias consumidoras.
- **Time de escalonamento:** `Sustentacao_N1`.
- **Onde saber mais:** [Auditoria de Estouros de SLA (`Consulta 4B`)](../03-dados-e-indicadores/queries-sql-server.sql) · [Painel de Indicadores Power BI](../03-dados-e-indicadores/painel-indicadores-powerbi.md).
