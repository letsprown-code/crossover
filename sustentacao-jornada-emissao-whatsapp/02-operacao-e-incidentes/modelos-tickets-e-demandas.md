# Modelos Práticos de Tickets — Incidente, Bug e Demanda de Melhoria

Este guia padroniza como a Sustentação de Jornadas Digitais registra e escalona **Incidentes**, **Bugs** e **Demandas de Melhoria** em ferramentas de gestão de chamados (Jira, ServiceNow ou Azure Boards), garantindo evidências completas logo na abertura e evitando retrabalho com Engenharia e Produto.

---

## 1. Quando Abrir Cada Tipo de Registro?

```mermaid
flowchart LR
  ENT["Sinal detectado<br/>(Alerta SQL, Log ou Suporte)"] --> P1{"A jornada em produção<br/>está quebrada/degradada agora?"}
  P1 -->|"Sim"| INC["🚨 INCIDENTE<br/>Foco: restaurar o serviço rápido<br/>(Contorno + SLA P1 a P4)"]
  P1 -->|"Não (ou já contornado)"| P2{"O sistema descumpriu uma<br/>regra que já existia?"}
  P2 -->|"Sim"| BUG["🐞 BUG DE SUSTENTAÇÃO<br/>Foco: corrigir defeito no código/API<br/>(Passos de reprodução + Log)"]
  P2 -->|"Não (é lacuna de jornada)"| DEM["✨ DEMANDA DE MELHORIA<br/>Foco: evitar recorrência na origem<br/>(Hipótese + Dado/Quando/Então)"]
  INC -. "Gera após contorno" .-> BUG
  INC -. "Gera após RCA" .-> DEM

  classDef inc fill:#fef2f2,stroke:#dc2626,color:#7f1d1d,stroke-width:1.5px;
  classDef bug fill:#fef3c7,stroke:#d97706,color:#78350f,stroke-width:1.5px;
  classDef dem fill:#ecfdf5,stroke:#059669,color:#064e3b,stroke-width:1.5px;
  class INC inc;
  class BUG bug;
  class DEM dem;
```

| Tipo no Sistema de Tickets | Objetivo Principal | Quem Recebe | Campos Obrigatórios na Abertura |
| :--- | :--- | :--- | :--- |
| **🚨 Incidente (`INC`)** | Estancar o impacto imediato no passageiro dentro do SLA (`P1` a `P4`). | Plantão `Sustentacao_N1`, `Motor_Emissao` ou `Integracoes_API` | `id_pedido`, `horas_ate_embarque`, severidade, query/evidência e ação de contorno. |
| **🐞 Bug (`BUG`)** | Corrigir falha técnica em comportamento já especificado (ex.: descarte silencioso de `401`). | Squad de Engenharia / Integrações | Ambiente, pré-condição, passos numerados de reprodução, resultado atual × esperado e log sem PII. |
| **✨ Demanda de Melhoria (`MEL`)** | Cobrir uma lacuna funcional que gera chamados repetidos no suporte. | Product Owner / Squad da Jornada | Recorrência medida no SQL, hipótese de impacto e critérios de aceite em `Dado / Quando / Então`. |

> 💡 **Nota de estudo (*QA + Sustentação*):** abrir um card para Engenharia dizendo apenas *"cliente reclamou que não recebeu WhatsApp"* gera pingue-pongue e dobra o **MTTR**. Já entregar o `codigo_erro_api`, a contagem no `SQL Server` e os dados pessoais mascarados (**LGPD**) permite ao time técnico atuar no primeiro minuto.

---

## 2. Exemplo Preenchido 1 — Bug Escalonado a partir de Incidente (`WEBHOOK_401`)

Card aberto para `Integracoes_API` logo após o contorno do incidente de limbo de `18/11/2026` (`INC-2026-016` a `INC-2026-021`):

| Campo do Ticket | Conteúdo Registrado pela Sustentação |
| :--- | :--- |
| **Título** | `[BUG][Disparo_WhatsApp] Eventos de emissão com PNR gravado são descartados sem retry ao receber HTTP 401` |
| **Tipo / Severidade** | `Bug de Produção` · **`P1 — Crítica`** *(afeta passageiros com `horas_ate_embarque <= 6`)* |
| **Chamados Vinculados** | `INC-2026-016` (`PED-98515`), `INC-2026-017` (`PED-98518`) a `INC-2026-021` (`6` pedidos afetados em `18/11`) |
| **Ambiente / Componente** | Produção · Conector `Disparo_WhatsApp` → Meta WhatsApp Cloud API (`POST /messages`) |
| **Passos para Reproduzir** | 1. Emitir pedido válido em *Staging* para gravar o PNR no `SQL Server`.<br/>2. Simular token `Bearer` expirado no Cofre de Segredos.<br/>3. Observar tentativa de envio do template `HSM-01` pelo disparador. |
| **Resultado Atual** | Conector recebe `WEBHOOK_401_UNAUTHORIZED`, mantém `status_whatsapp = 'Nao_Disparado'`, **não** envia o evento para fila *Dead-Letter (DLQ)* e **não** dispara alerta para o plantão. |
| **Resultado Esperado** | 1. Disparar alerta crítico no 1º `HTTP 401/403`.<br/>2. Reter o evento em DLQ e, após renovação do token, reprocessar ordenando por `horas_ate_embarque ASC`. |
| **Evidência Técnica (PII Mascarado)** | Query `Consulta 1B` retornou `6` linhas `Nao_Disparado`.<br/>Log: `2026-11-18T08:12:04Z ERROR [Disparo_WhatsApp] ped=PED-98515 to=+5511*****8910 auth=Bearer *** status=401` |

---

## 3. Exemplo Preenchido 2 — Demanda de Melhoria Preventiva (`Pix Expirado 60 min`)

Demanda aberta pela Sustentação para Produto/Engenharia ao identificar abertura recorrente de chamados por lacuna funcional na régua de pagamento via Pix:

| Campo do Ticket | Conteúdo Registrado pela Sustentação |
| :--- | :--- |
| **Título** | `[MELHORIA][WhatsApp] Disparar aviso automático (HSM-05) quando QR Code Pix expirar após 60 minutos sem pagamento` |
| **Tipo / Prioridade** | `Demanda de Melhoria Preventiva` · **`P2 — Alta`** *(redução de chamados recorrentes e atrito no pagamento)* |
| **Contexto e Evidência do Problema** | Na regra atual, solicitações de compra via **Pix** só seguem para `Fila_Emissao` após confirmação do pagamento (janela de `60 min`). Quando o cliente fecha a tela sem pagar, o pedido é cancelado no minuto `61`, mas **nenhuma mensagem de cancelamento é disparada no WhatsApp** — gerando contatos evitáveis no `Atendimento_Humano` de clientes perguntando se o pedido segue ativo. |
| **Hipótese de Resultado** | *Acreditamos que* notificar automaticamente no WhatsApp (`HSM-05`, categoria `UTILITY`) o cancelamento por expiração do Pix aos `60 minutos` *vai eliminar* a dúvida sobre pedidos não pagos *para* pessoas compradoras via Pix. *Saberemos que deu certo quando* os tickets de dúvida sobre "status de Pix expirado" caírem em `>= 70%` em `30 dias`. |
| **Critérios de Aceite (`Dado / Quando / Então`)** | • **Cenário 1 (Pix expira sem pagamento):** **Dado** um pedido gerado via Pix ainda pendente, **Quando** completar `60 minutos` sem confirmação do pagamento, **Então** o sistema cancela a solicitação de compra, **não** envia para `Fila_Emissao` e dispara o template `HSM-05` (`pix_expirado_60min_v1`).<br/>• **Cenário 2 (Pix pago dentro do prazo):** **Dado** um pedido Pix pago até o minuto `59`, **Quando** o gateway confirmar a liquidação, **Então** cancela o timer de expiração, envia para emissão e dispara o `HSM-02` (`solicitacao_em_emissao_v1`). |
| **Homologação Vinculada** | Caso de teste **`CT-02`** em [`checklist-homologacao-fluxo.md`](../04-qualidade-e-documentacao/checklist-homologacao-fluxo.md) + template **`HSM-05`** em [`playbook-comunicacao-faq.md`](../04-qualidade-e-documentacao/playbook-comunicacao-faq.md). |
