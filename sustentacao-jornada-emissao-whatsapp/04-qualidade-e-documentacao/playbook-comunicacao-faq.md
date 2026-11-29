# Playbook de Comunicação Proativa e FAQ Operacional — WhatsApp

Guia prático que alinha **Sustentação Técnica**, **Chatbot (WhatsApp Cloud API)** e **Atendimento Humano** para informar pessoas passageiras com clareza durante falhas de emissão ou entrega do localizador (PNR), reduzindo ansiedade e chamados duplicados.

> 📌 **Sobre os dados deste estudo de caso:** os códigos de erro, tempos de embarque e chamados citados (`INC-2026-001` a `INC-2026-030` em [`base-incidentes-emissao.csv`](../03-dados-e-indicadores/base-incidentes-emissao.csv)) são **dados simulados para portfólio**, baseados nas diretrizes oficiais de templates `UTILITY` da Meta WhatsApp Cloud API.

---

## 1. Régua de Comunicação Proativa por Falha e Janela de Embarque

A régua combina o código técnico da falha com as horas restantes até o voo (`horas_ate_embarque`) para decidir quando notificar automaticamente e quando escalar direto para `Atendimento_Humano`:

```mermaid
flowchart TD
  EV["Evento pós-compra<br/>registrado no SQL Server"] --> ST{"Qual o estado da<br/>emissão e do disparo?"}

  ST -->|"PNR emitido + Webhook 200"| T1["Disparar HSM 01:<br/>Confirmação com PNR"]
  ST -->|"HTTP_504_TIMEOUT<br/>(Retorno_API / Fila_Emissao)"| J1{"Embarque <= 6h<br/>(Severidade P1)?"}
  ST -->|"WEBHOOK_401_UNAUTHORIZED<br/>(PNR já emitido no limbo)"| T3["Corrigir token + Disparar HSM 03:<br/>Envio prioritário do PNR"]
  ST -->|"ERR_CIA_AEREA_TARIFA<br/>(Retorno_API)"| T4["Disparar HSM 04:<br/>Ajuste assistido + Fila Humana"]
  ST -->|"WPP_131026_UNDELIVERABLE<br/>(status_whatsapp = Failed)"| T5["Acionar Fallback 05:<br/>E-mail + SMS + Painel do Cliente"]

  J1 -->|"Sim (<= 6h · P1)"| P1A["Disparar HSM 02 +<br/>Prioridade máxima N2 / Humano"]
  J1 -->|"Não (> 6h · P2 a P4)"| P2A["Disparar HSM 02 +<br/>Aguardar fila de retentativa"]

  T5 --> J2{"Embarque <= 6h<br/>(ex.: INC-2026-009)?"}
  J2 -->|"Sim"| LIG["Contato ativo imediato por<br/>Atendimento_Humano (telefone/e-mail)"]
  J2 -->|"Não"| MON["Monitorar leitura do e-mail/SMS"]
```

> 💡 **Nota de estudo:** separar a régua por `horas_ate_embarque <= 6` protege quem já está a caminho do aeroporto (como `INC-2026-001`, `INC-2026-009` e `INC-2026-016`) sem congestionar o atendimento humano com voos que só partem em 3 a 7 dias (`P3` e `P4`).

---

## 2. Templates HSM Aprovados (Meta Cloud API — Categoria `UTILITY`)

Todos os templates seguem boas práticas de UX Writing e redação transacional: **informação principal na primeira linha**, **segunda pessoa ("você")**, **frases curtas em ordem direta** e **botão começando com verbo**.

| ID e Nome Técnico | Gatilho Operacional | Texto do Template (`pt_BR` · Categoria `UTILITY`) | Variáveis (`{{n}}`) | Botão de Ação (CTA) |
| :--- | :--- | :--- | :--- | :--- |
| **`HSM-01`**<br/>`emissao_confirmada_pnr_v1` | Fluxo normal: PNR gravado e webhook `200 OK` | Sua passagem para **{{2}}** está emitida, **{{1}}**! ✈️<br/>Código localizador (PNR): **{{3}}**<br/>Voo e partida: **{{4}}**<br/>Use o localizador no site ou aplicativo da companhia aérea para fazer o check-in. | `{{1}}` Primeiro nome<br/>`{{2}}` Destino<br/>`{{3}}` Código PNR<br/>`{{4}}` Data e horário | `Ver detalhes do voo` |
| **`HSM-02`**<br/>`solicitacao_em_emissao_v1` | Pré-autorização aprovada ou Pix pago → pedido entra em retentativa *(até `24h` ou reduzida no mesmo dia)* | Recebemos o pagamento do pedido **{{1}}**, **{{2}}**! ✅<br/>Sua solicitação seguiu para emissão na companhia aérea (prazo de até **{{3}}**).<br/>Você não precisa comprar novamente: avisaremos por aqui assim que o localizador sair. | `{{1}}` `id_pedido`<br/>`{{2}}` Primeiro nome<br/>`{{3}}` Prazo da janela | `Consultar etapa no WhatsApp` |
| **`HSM-03`**<br/>`contingencia_envio_pnr_v1` | Reprocessamento pós-limbo `WEBHOOK_401_UNAUTHORIZED` *(ex.: `PED-98515` a `PED-98533`)* | Sua passagem já estava emitida e aqui está o seu localizador, **{{1}}**! ✈️<br/>Código localizador (PNR): **{{2}}**<br/>Pedido **{{3}}** · Voo em **{{4}}**.<br/>Tivemos um atraso apenas no envio desta mensagem, mas seu embarque está garantido. | `{{1}}` Primeiro nome<br/>`{{2}}` Código PNR<br/>`{{3}}` `id_pedido`<br/>`{{4}}` Data e horário | `Acessar meu bilhete` |
| **`HSM-04`**<br/>`cancelamento_alteracao_tarifa_v1` | Fim da janela de retentativas por oscilação tarifária (`ERR_CIA_AEREA_TARIFA`) sem emissão | Não foi possível concluir a emissão do pedido **{{1}}**, **{{2}}**, devido à variação tarifária na companhia aérea.<br/>Sua solicitação foi cancelada sem custo: **{{3}}**.<br/>Se quiser buscar uma nova opção de voo, fale com nosso time abaixo. | `{{1}}` `id_pedido`<br/>`{{2}}` Primeiro nome<br/>`{{3}}` *Pré-autorização liberada* **ou** *Pix devolvido automaticamente (regra BC)* | `Buscar novo voo` |
| **`HSM-05`** *(Melhoria Preventiva)*<br/>`pix_expirado_60min_v1` | QR Code Pix não pago após **`60 minutos`** (`Pagamento` / expiração) | O prazo de 60 minutos para pagamento via Pix do pedido **{{1}}** encerrou, **{{2}}**.<br/>Sua solicitação de compra foi cancelada automaticamente e nenhuma cobrança foi feita.<br/>Caso ainda queira viajar, inicie um novo pedido atualizado. | `{{1}}` `id_pedido`<br/>`{{2}}` Primeiro nome | `Fazer nova busca` |
| **`FALLBACK-06`**<br/>*(E-mail + SMS de contingência)* | `WPP_131026_UNDELIVERABLE` (`status_whatsapp = 'Failed'`, *ex.: `PED-98419`, `PED-98467`*) | **SMS:** `Passagem emitida! Pedido {{1}}, localizador (PNR): {{2}} para o voo de {{3}}. Detalhes enviados ao seu e-mail.` | `{{1}}` `id_pedido`<br/>`{{2}}` Código PNR<br/>`{{3}}` Data e horário | Link direto autenticado no e-mail: `Abrir comprovante do bilhete` |

---

## 3. Diretrizes de LGPD e Regras da Meta Cloud API

Regras obrigatórias revisadas pelas frentes de **Privacidade (Brandeis)** e **Fluxo Conversacional (Turing)**:

| Tema | Regra operacional |
| :--- | :--- |
| **Opt-in transacional** | Só dispare templates HSM para pessoas que informaram o celular no checkout com ciência de recebimento de atualizações do pedido, registrando data, hora e canal do aceite. |
| **Minimização de dados (LGPD)** | Nunca envie CPF completo, número de documento de identidade, final de cartão ou link sem autenticação no corpo do WhatsApp ou SMS. Envie apenas primeiro nome, `id_pedido`, trecho/horário e código localizador (PNR). |
| **Categoria correta na Meta** | Mantenha todos os templates de pós-compra estritamente neutros e sem oferta comercial para preservar aprovação na categoria **`UTILITY`** (evitando reclassificação para `MARKETING` ou bloqueio por qualidade). |
| **Janela de 24h e transbordo** | Mensagens livres só podem ser enviadas dentro de `24h` após interação da pessoa usuária. Em toda conversa automatizada, exiba aviso de atendimento virtual e opção imediata de falar com `Atendimento_Humano`. |

> *Nota de conformidade: este guia é um artefato técnico-operacional de portfólio e não substitui a revisão jurídica de pessoa advogada ou encarregada de dados (DPO).*

---

## 4. FAQ Operacional para Atendimento Humano (Orientado ao Objetivo)

Em vez de perguntas genéricas, este FAQ organiza os **5 objetivos reais** que levam a pessoa passageira a procurar o suporte durante um incidente — indicando exatamente **o que o atendente deve conferir no banco** antes de responder.

> 💡 **Nota de estudo:** estruturar FAQs por **objetivo/resposta** (técnica de Technical Writing difundida por Tom Johnson e estudada na formação da Alura) acelera a leitura do agente N1 sob pressão e entrega uma ação clara ao cliente.

### 4.1. "Meu cartão já foi cobrado e quero saber se minha passagem foi emitida"
- **O que conferir antes de responder:** consulte o `id_pedido` no SQL Server. Verifique se já existe código PNR gravado e qual o valor de `etapa_falha` e `status_whatsapp`.
- **Cenário A — PNR já existe e `status_whatsapp = 'Nao_Disparado'` ou `'Failed'` *(ex.: `PED-98515` ou `PED-98419`)*:**
  - Informe imediatamente o código localizador (PNR) na primeira frase, tranquilize sobre o embarque e confirme o e-mail/telefone para reenvio do comprovante.
- **Cenário B — Sem PNR e `codigo_erro_api = 'HTTP_504_TIMEOUT'` *(ex.: `PED-98440`)*:**
  - Confirme que o pagamento está seguro, oriente a **não refazer a compra** e, se `horas_ate_embarque <= 6`, escale como `P1` para `Motor_Emissao` acompanhando o chamado até sair o PNR.

### 4.2. "Meu voo sai nas próximas 6 horas e ainda não recebi o localizador no WhatsApp"
- **O que conferir antes de responder:** valide `horas_ate_embarque <= 6` (classificação automática **`P1`**, SLA `<= 1h`). Cheque se o PNR já consta emitido no motor de reserva.
- **Como agir e responder:**
  1. Se o PNR já estiver emitido (como em `INC-2026-009` ou `INC-2026-016`), envie o localizador na hora pelo canal ativo e por e-mail.
  2. Se a emissão estiver travada em `Retorno_API` ou `Fila_Emissao` (como em `INC-2026-001` e `INC-2026-005`), acione imediatamente a fila prioritária de `Motor_Emissao` via canal de incidente `P1` e atualize o passageiro a cada `15` minutos até a liberação do bilhete.

### 4.3. "Recebi aviso de ajuste na emissão e quero garantir meu embarque sem pagar diferença indevida"
- **O que conferir antes de responder:** confirme se `codigo_erro_api = 'ERR_CIA_AEREA_TARIFA'` *(ex.: `INC-2026-006`, `INC-2026-012`)* e verifique no backoffice da companhia aérea se há assento equivalente no mesmo voo.
- **Como agir e responder:** explique que o pagamento original está identificado, acione `Motor_Emissao` para emissão manual assistida conforme a política comercial vigente e envie o PNR confirmado ao finalizar.

### 4.4. "Meu número de WhatsApp mudou ou está sem sinal e quero receber meu bilhete por outro canal"
- **O que conferir antes de responder:** verifique se o chamado apresenta `WPP_131026_UNDELIVERABLE` e `status_whatsapp = 'Failed'` *(ex.: `INC-2026-002`, `INC-2026-023`)* e confirme a identidade do titular (sem solicitar senha ou dados completos de cartão).
- **Como agir e responder:** dispare o comprovante para o e-mail cadastrado, informe o PNR no atendimento em andamento e oriente a atualizar o telefone apenas na área logada do cliente para próximas viagens.

### 4.5. "Meu pagamento ainda aparece em análise e quero saber se devo comprar de novo"
- **O que conferir antes de responder:** confirme `etapa_falha = 'Pagamento'` e `codigo_erro_api = 'NONE'` *(ex.: `INC-2026-004`, `INC-2026-011`, `INC-2026-025`)* junto ao status do gateway/antifraude.
- **Como agir e responder:** oriente a **não realizar nova compra** antes do retorno final da análise para evitar duplicidade. Informe o prazo da conciliação conforme a janela do voo e, se ultrapassar o tempo esperado, escale para `Sustentacao_N1`.

---

## Documentos Relacionados

- [Matriz de Severidade (`P1`–`P4`) e Acordos de SLA](../02-operacao-e-incidentes/matriz-severidade-sla.md)
- [Guia de Troubleshooting de Emissão](../02-operacao-e-incidentes/guia-troubleshooting-emissao.md)
- [Checklist de Homologação do Fluxo (`CT-01` a `CT-08`)](checklist-homologacao-fluxo.md)
