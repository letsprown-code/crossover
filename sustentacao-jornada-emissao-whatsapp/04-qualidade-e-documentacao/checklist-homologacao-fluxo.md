# Checklist de Homologação do Fluxo — Emissão e Disparo WhatsApp

Roteiro padronizado de Garantia de Qualidade (QA) para validar deploys, ajustes de payload HSM e correções de webhook antes da liberação em produção, prevenindo regressões na entrega do localizador (PNR).

> 📌 **Sobre os dados deste estudo de caso:** os chamados e pedidos citados como referência (`INC-2026-001` a `INC-2026-030` em [`base-incidentes-emissao.csv`](../03-dados-e-indicadores/base-incidentes-emissao.csv)) são **dados simulados para portfólio**, baseados em integrações reais de pós-compra aéreo e Meta WhatsApp Cloud API.

---

## 1. Fluxo de Homologação Antes do Deploy

Nenhuma alteração no `Motor_Emissao` ou no conector `Disparo_WhatsApp` sobe para produção sem percorrer as quatro etapas abaixo em ambiente de *Staging*:

```mermaid
flowchart LR
  A["1. Preparar Massa<br/>(Pedidos simulados +<br/>Mocks Cia Aérea/Meta)"] --> B["2. Executar CT-01 a CT-08<br/>(Fluxo feliz, erros HTTP,<br/>idempotência e LGPD)"]
  B --> C["3. Auditar SQL + Logs<br/>(Status no banco vs.<br/>Webhook + PII mascarado)"]
  C --> D{"4. Todos os CTs<br/>aprovados?"}
  D -->|"Não (Bloqueio)"| E["Reabrir card para<br/>Engenharia / Integrações"]
  E --> B
  D -->|"Sim (Sign-off QA)"| F["Liberar Deploy +<br/>Monitoramento Assistido (30 min)"]
```

> 💡 **Nota de estudo:** em mensageria assíncrona, testar só o "fluxo feliz" (`HTTP 200`) esconde os piores incidentes de produção. Homologar **falha de autenticação (`401`)**, **retentativa sem duplicidade (idempotência)** e **mascaramento de dados pessoais nos logs** evita tanto o limbo de bilhetes quanto vazamentos de LGPD.

---

## 2. Matriz de Casos de Teste (`CT-01` a `CT-08`)

Execute todos os cenários abaixo em *Staging* usando números de telefone de teste habilitados na conta Sandbox da Meta Cloud API:

| ID | Cenário e Referência na Base | Pré-condição | Dado / Quando / Então (Resumo BDD) | Resultado Esperado (SQL Server + WhatsApp) | Severidade se Falhar |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`CT-01`** | **Fluxo feliz ponta a ponta**<br/>*(Padrão operacional)* | Cartão aprovado, API da cia aérea ativa e token Meta válido | **Dado** um pedido pago,<br/>**Quando** a cia aérea retorna o PNR,<br/>**Então** o sistema grava o bilhete e dispara o template HSM | Banco grava PNR sem erro (`codigo_erro_api = 'NONE'`); webhook da Meta atualiza `status_whatsapp` em sequência `Sent` → `Delivered` → `Read` em até `30s` | **`P1` (Bloqueante)** — impede qualquer deploy |
| **`CT-02`** | **Pré-autorização / Pix e expiração de 60 min**<br/>*(Ref.: `INC-2026-004`, `INC-2026-011`, `INC-2026-025`)* | Pedido aguardando pré-autorização ou QR Code Pix com TTL de `60 min` (`Pagamento` / `NONE`) | **Dado** um pedido Pix não pago após `60 min`,<br/>**Quando** o tempo limite expira,<br/>**Então** cancela a solicitação sem ir para emissão e dispara `HSM-05` | Nenhum pedido sem pagamento confirmado entra em `Fila_Emissao`; se o Pix expirar aos `60 min`, cancela e avisa no WhatsApp (`HSM-05`) | **`P1` (Bloqueante)** — risco financeiro e abertura recorrente de chamados |
| **`CT-03`** | **Timeout na API da Cia Aérea**<br/>*(Ref.: `INC-2026-001`, `INC-2026-005`, `INC-2026-010`)* | Mock da cia aérea configurado com latência `> 30s` (`HTTP_504_TIMEOUT`) | **Dado** um pedido pago em emissão,<br/>**Quando** `Retorno_API` responde `HTTP_504_TIMEOUT`,<br/>**Então** agenda retentativa sem cobrar de novo | Registro marca `etapa_falha = 'Retorno_API'` e `codigo_erro_api = 'HTTP_504_TIMEOUT'`; aciona alerta para `Motor_Emissao`; se `horas_ate_embarque <= 6`, classifica como `P1` | **`P1` (Bloqueante)** — risco de perda de janela de tarifa ou perda de voo |
| **`CT-04`** | **Retentativa por oscilação tarifária e estorno automático**<br/>*(Ref.: `INC-2026-006`, `INC-2026-012`, `INC-2026-024`)* | Mock retorna tarifa acima do teto cotado (ex.: `30k` → `55k` milhas · `ERR_CIA_AEREA_TARIFA`) | **Dado** um pedido em retentativa variável (até `24h` ou janela curta no mesmo dia),<br/>**Quando** o prazo encerra sem voltar ao teto,<br/>**Então** cancela, devolve o valor e dispara `HSM-04` | Se voltar ao teto no prazo, emite e envia `HSM-01`; se esgotar a janela, libera a pré-autorização do cartão ou devolve o Pix automaticamente (regra BC) e envia `HSM-04` | **`P2` (Alta)** — proteção financeira e transparência no WhatsApp |
| **`CT-05`** | **Falha de entrega no WhatsApp**<br/>*(Ref.: `INC-2026-002`, `INC-2026-009`, `INC-2026-029`)* | Número destino inválido ou sem WhatsApp (`WPP_131026_UNDELIVERABLE`) | **Dado** um PNR emitido com sucesso,<br/>**Quando** a Meta devolve erro `131026` no `Disparo_WhatsApp`,<br/>**Então** aciona fallback por e-mail/SMS e fila humana | Atualiza `status_whatsapp = 'Failed'` e `codigo_erro_api = 'WPP_131026_UNDELIVERABLE'`; envia e-mail/SMS automático com o PNR e roteia para `Atendimento_Humano` | **`P2` (Alta)** — passageiro fica sem PNR em voos próximos |
| **`CT-06`** | **Expiração/rotação de token do webhook (Pós-RCA 18/11)**<br/>*(Ref.: `INC-2026-016` a `INC-2026-021` e `INC-2026-026`)* | Simular credencial inválida (`WEBHOOK_401_UNAUTHORIZED`) e, em seguida, rotacionar token | **Dado** um lote de bilhetes emitidos durante falha `401`,<br/>**Quando** o token é renovado,<br/>**Então** o alerta dispara em `< 2 min` e a fila retida reprocessa 100% | Durante a falha, eventos ficam preservados em Dead-Letter Queue (`status_whatsapp = 'Nao_Disparado'`, `Integracoes_API`); após renovar o token, todos mudam para `Sent`/`Delivered` sem perda | **`P1` (Bloqueante)** — previne reincidência do limbo de 18/11 |
| **`CT-07`** | **Idempotência no reprocessamento de fila**<br/>*(Prevenção de disparo duplicado)* | Lote misto contendo `2` pedidos `Nao_Disparado` e `2` pedidos já em `Sent`/`Delivered` | **Dado** o comando de reprocessamento do limbo,<br/>**Quando** o job varre os pedidos do período,<br/>**Então** envia HSM apenas para `Nao_Disparado` | Chave de idempotência (`id_pedido + template_name`) bloqueia reenvio para pedidos já `Sent`, `Delivered` ou `Read`; zero mensagens duplicadas no WhatsApp | **`P2` (Alta)** — evita spam, confusão e custo extra de HSM |
| **`CT-08`** | **Segurança e LGPD nos logs e payloads**<br/>*(Revisão Brandeis + Hopper)* | Nível de log `INFO`/`ERROR` ativo em *Staging* durante `CT-01` e `CT-06` | **Dado** o processamento de emissão e disparo,<br/>**Quando** inspecionamos logs de aplicação e tabelas de auditoria,<br/>**Então** nenhum dado pessoal ou segredo aparece em texto aberto | CPF (`***.456.789-**`), telefone (`+55 11 *****-8910`), cartão e header `Authorization: Bearer ***` aparecem mascarados em 100% dos logs | **`P1` (Bloqueante)** — violação de segurança e LGPD (Lei 13.709/2018) |

---

## 3. Critérios de Aceite para Produção (*Definition of Done*)

Marque cada item antes de autorizar a janela de deploy:

- [ ] **100% dos casos bloqueantes (`CT-01`, `CT-02`, `CT-03`, `CT-06` e `CT-08`) aprovados** com evidência anexada no card da mudança (captura do retorno HTTP, resultado da query SQL e print da mensagem no Sandbox).
- [ ] **Zero regressão no Contrato de Dados:** todas as gravações na tabela `fato_incidentes_emissao` respeitam os tipos e valores permitidos em [`AGENTS.md`](../AGENTS.md).
- [ ] **Alertas de observabilidade ativos:** monitor de `WEBHOOK_401_UNAUTHORIZED` e query de detecção de limbo ([`queries-sql-server.sql`](../03-dados-e-indicadores/queries-sql-server.sql)) validados junto ao time de `Sustentacao_N1` e `Integracoes_API`.
- [ ] **Templates HSM aprovados na Meta:** todos os templates referenciados no código estão com status `APPROVED` na categoria `UTILITY` (conforme [`playbook-comunicacao-faq.md`](playbook-comunicacao-faq.md)).
- [ ] **Validação de privacidade concluída:** confirmada a ausência de tokens, CPFs completos, números de cartão ou telefones sem máscara nos logs exportados (`CT-08`).
- [ ] **Plano de rollback e janela assistida definidos:** script de reversão pronto e analista de sustentação escalado para acompanhar os primeiros `30` minutos pós-deploy.

---

## Documentos Relacionados

- [RCA — Limbo de Emissão e Notificação em 18/11 (`INC-2026-016` a `INC-2026-021`)](../02-operacao-e-incidentes/rca-limbo-emissao-notificacao.md)
- [Consultas de Diagnóstico em SQL Server (`queries-sql-server.sql`)](../03-dados-e-indicadores/queries-sql-server.sql)
- [Playbook de Comunicação Proativa e FAQ para Atendimento Humano](playbook-comunicacao-faq.md)
