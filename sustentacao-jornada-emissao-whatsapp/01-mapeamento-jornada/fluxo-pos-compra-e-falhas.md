# Mapeamento da Jornada Pós-Compra e Pontos de Falha

Este documento parte da **dor real do passageiro** (*PAX, sigla usada pelas companhias aéreas e agências de viagem para passageiro*) após o pagamento para mapear a arquitetura de confirmação e entrega do **código localizador** (*PNR — Passenger Name Record*) via WhatsApp, destacando onde a comunicação síncrona e assíncrona falha.

> 📌 **Cenário e datas simulados:** todos os chamados (`INC-2026-001` a `INC-2026-030`) e datas citados (`Nov/2026`, `18/11/2026` e `23/11/2026`) pertencem a uma base fictícia construída para demonstração técnica de portfólio.

| Seção / Diagrama | Pergunta que responde |
| :--- | :--- |
| [O Problema na Vida Real](#0-o-problema-na-vida-real--solicitação-de-compra-milhas-e-janela-dinâmica) | O que o passageiro sente e o que acontece nos bastidores quando o código localizador atrasa? |
| [Diagrama C4 Nível 1 (Contexto)](#1-diagrama-c4-nível-1-contexto--ecossistema-pós-compra) | Quem participa da jornada pós-compra e com quais provedores externos a plataforma conversa? |
| [Diagrama C4 Nível 2 (Containers)](#2-diagrama-c4-nível-2-containers--serviços-internos-e-as-4-etapas-de-falha) | Quais serviços internos processam o pedido e em qual peça nasce cada `etapa_falha`? |
| [Fluxograma: Caminho Feliz vs. Falhas](#3-fluxograma-de-execução--caminho-feliz-vs-3-ramificações-críticas) | O que acontece em tempo de execução no caminho ideal e nos erros `504`, `401` e `131026`? |
| [Matriz Sintoma × Causa × Evidência](#4-matriz-de-correlação--sintoma-causa-técnica-e-evidência) | Como ligar a queixa do passageiro ao `codigo_erro_api`, ao `SQL Server` e aos casos da base CSV? |

---

## 0. O Problema na Vida Real — Solicitação de Compra, Milhas e Janela Dinâmica

Na plataforma, o cliente escolhe um voo sem saber se a emissão nos bastidores será **convencional (pagante)** ou **com milhas**. O pedido entra como uma **Solicitação de Compra** (com **pré-autorização no cartão de crédito** ou pagamento via **Pix**) e enfrenta três realidades operacionais:

| Regra do Negócio | O que acontece nos bastidores | Onde mora o perigo na jornada WhatsApp |
| :--- | :--- | :--- |
| **1. Tarifa flutuante em milhas (`ERR_CIA_AEREA_TARIFA`)** | O voo foi cotado a `30.000 milhas`, mas subiu para `55.000` → `40.000` → `31.000` durante o checkout. O robô só emite se voltar a **`<= 30.000 milhas`**. | Se o cliente não souber que sua solicitação está em processamento normal, acha que houve erro e tenta comprar de novo. |
| **2. Retentativa adaptativa (*janela dinâmica*)** | O robô tenta de novo em intervalos variáveis por **até `24h`** (ou em **janela reduzida** quando o voo é no mesmo dia). Se esgotar o prazo, cancela a solicitação, libera a pré-autorização do cartão ou devolve o Pix automaticamente (regra do Banco Central). | Em voos no mesmo dia (`horas_ate_embarque <= 6`), qualquer falha técnica (`HTTP_504_TIMEOUT`) consome a janela curta; e se cancelar, o aviso de estorno no WhatsApp precisa ser imediato. |
| **3. Limbo pós-emissão (`WEBHOOK_401` / `131026`)** | O robô conseguiu emitir nas `<= 30.000 milhas` e gravou o código localizador no `SQL Server`, mas o disparo no WhatsApp falhou. | Pior cenário silencioso: o bilhete já existe e o pagamento foi capturado, mas o passageiro acha que segue sem passagem. |

> 💡 **Nota de estudo — Vocabulário do setor aéreo:** no Brasil, passageiros e atendimento falam sempre **código localizador** — chamado tecnicamente nos sistemas de reservas das companhias aéreas de **PNR** (*Passenger Name Record*). Usar "código localizador" mantém a comunicação acessível sem perder precisão técnica.

---

## 1. Diagrama C4 Nível 1 (Contexto) — Ecossistema Pós-Compra

```mermaid
flowchart TB
    pax(["👤 Passageiro<br/>compra a passagem e aguarda<br/>o código localizador no WhatsApp"])
    ops(["👤 Sustentação & Atendimento<br/>monitora filas, trata incidentes<br/>e aciona contingência humana"])

    plataforma["<b>Plataforma Pós-Compra Aéreo</b><br/>orquestra confirmação do pagamento,<br/>emissão do bilhete e disparo ativo"]

    gateway["Gateway de Pagamento<br/>adquirente e antifraude"]
    cia["API da Companhia Aérea<br/>GDS (sistema global de reservas)"]
    meta["WhatsApp Business Cloud API<br/>Meta / entrega de mensagens HSM"]

    gateway -- "confirma captura do pagamento" --> plataforma
    plataforma <-- "solicita emissão e recebe localizador" --> cia
    plataforma <-- "dispara HSM e recebe status de entrega" --> meta
    meta -- "entrega código localizador" --> pax
    ops -- "investiga SQL, logs e reprocessa" --> plataforma

    classDef pessoa fill:#eff6ff,stroke:#2563eb,color:#1e3a8a
    classDef sistema fill:#1d4ed8,stroke:#1e3a8a,color:#ffffff
    classDef externo fill:#e5e7eb,stroke:#6b7280,color:#111827

    class pax,ops pessoa
    class plataforma sistema
    class gateway,cia,meta externo
```

**Legenda do Diagrama C4 Nível 1 (Contexto):** formato oval `(["👤 ..."])` em 🟦 azul claro = pessoas (passageiro e equipe de operação) · retângulo `["..."]` em 🟦 azul escuro = sistema central pós-compra · retângulo `["..."]` em ⬜ cinza = sistemas externos terceiros (**HSM** = *modelo de mensagem oficial aprovado pela Meta*).

O passageiro **nunca** enxerga as integrações internas: para ele, assim que o pagamento é confirmado, o código localizador deve chegar no WhatsApp sem atrito.

---

## 2. Diagrama C4 Nível 2 (Containers) — Serviços Internos e as 4 Etapas de Falha

```mermaid
flowchart LR
    gw["Gateway de<br/>Pagamento"]
    gds["API Companhia<br/>Aérea (GDS)"]
    meta["WhatsApp Cloud API<br/>(Meta)"]
    pax(["👤 Passageiro<br/>(WhatsApp)"])

    subgraph plat["Plataforma Pós-Compra Aéreo (Containers Internos)"]
        pag["Receptor de Pagamento<br/><b>Etapa: Pagamento</b>"]
        fila[["Fila de Eventos<br/><b>Etapa: Fila_Emissao</b>"]]
        motor["Motor de Emissão<br/><b>Etapa: Retorno_API</b>"]
        db[("SQL Server<br/>Pedidos + fato_incidentes_emissao")]
        disp["Disparador Webhook HSM<br/><b>Etapa: Disparo_WhatsApp</b>"]
    end

    gw -- "1. callback de aprovação" --> pag
    pag -- "2. enfileira pedido" --> fila
    fila -- "3. consome lote" --> motor
    motor <-- "4. reserva assento / localizador" --> gds
    motor -- "5. grava localizador emitido" --> db
    db -- "6. aciona evento de envio" --> disp
    disp <-- "7. POST template HSM / status" --> meta
    meta -- "8. entrega mensagem" --> pax

    classDef pessoa fill:#eff6ff,stroke:#2563eb,color:#1e3a8a
    classDef atencao fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f
    classDef critico fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    classDef dados fill:#d1fae5,stroke:#059669,stroke-width:2px,color:#064e3b
    classDef externo fill:#e5e7eb,stroke:#6b7280,color:#111827

    class pax pessoa
    class pag,fila atencao
    class motor,disp critico
    class db dados
    class gw,gds,meta externo
```

**Legenda do Diagrama C4 Nível 2 (Containers):** `(["👤 ..."])` = pessoa · `["..."]` = aplicações/serviços · `[["..."]]` = fila assíncrona · `[("...")]` = banco de dados (`SQL Server`). Cores de risco: 🟥 vermelho = integrações críticas externas (`21` dos `30` incidentes simulados) · 🟨 amarelo = pontos de latência interna (`9` dos `30` incidentes, sendo `7` `NONE` e `2` timeouts na fila) · 🟩 verde = persistência oficial · ⬜ cinza = provedores externos.

> 💡 **Nota de estudo — Erro síncrono (`504`) vs. Falha assíncrona ("Limbo" `401`):**
> No `HTTP_504_TIMEOUT`, a falha é **síncrona** antes de existir bilhete: o `Motor_Emissao` chama a companhia aérea e não recebe o código localizador a tempo. Já no `WEBHOOK_401_UNAUTHORIZED`, a falha é **assíncrona pós-emissão**: o bilhete **já foi emitido e salvo no `SQL Server`**, mas o disparo para a API do WhatsApp é rejeitado por **expiração da chave de acesso (token)** — deixando o passageiro às cegas ("no limbo"), embora seu assento esteja garantido.

---

## 3. Fluxograma de Execução — Caminho Feliz vs. 3 Ramificações Críticas

```mermaid
flowchart TD
    INI(["Início: Pagamento confirmado no Gateway<br/>(id_pedido liberado)"]) --> FILA[["Fila e Robô do Motor de Emissão<br/>Solicita bilhete na API da Cia Aérea"]]
    FILA --> D_CIA{"1. Cia Aérea gerou o<br/>código localizador?"}

    D_CIA -- "Não (504 Timeout ou Tarifa)" --> REG_ERR["Registra falha em Retorno_API<br/>(reserva ainda sem localizador)"]
    REG_ERR --> DB_ERR[("SQL Server<br/>status_whatsapp = Nao_Disparado")]
    DB_ERR --> FIM_R1(["Fim — Ramificação 1: 🚨 Retido na Cia Aérea<br/>(ex.: INC-2026-001, INC-2026-006)"])

    D_CIA -- "Sim (HTTP 200 OK)" --> DB_OK[("SQL Server<br/>Grava código localizador emitido")]
    DB_OK --> HOOK["Aciona Disparador Webhook<br/>para envio no WhatsApp"]
    HOOK --> D_TOK{"2. Chave de acesso (token)<br/>está válida na Meta?"}

    D_TOK -- "Não (WEBHOOK_401_UNAUTHORIZED)" --> DB_LIMBO[("SQL Server<br/>Mantém Nao_Disparado")]
    DB_LIMBO --> FIM_R2(["Fim — Ramificação 2: 🚨 Limbo Pós-Emissão<br/>(Bilhete emitido, cliente no escuro · INC-2026-016 a 021)"])

    D_TOK -- "Sim (HTTP 200 Accepted)" --> ENV[/"Envia mensagem HSM com<br/>código localizador no WhatsApp"/]
    ENV --> D_ENT{"3. Aparelho do passageiro<br/>recebeu a mensagem?"}

    D_ENT -- "Não (WPP_131026_UNDELIVERABLE)" --> DB_FAIL[("SQL Server<br/>Atualiza status_whatsapp = Failed")]
    DB_FAIL --> FIM_R3(["Fim — Ramificação 3: ⚠️ Falha de Entrega<br/>(Transbordo p/ Atendimento_Humano · INC-2026-002, 009)"])

    D_ENT -- "Sim (Delivered / Read)" --> FIM_OK(["Fim — Caminho Feliz: ✅ Passageiro recebe<br/>código localizador no WhatsApp"])

    classDef terminal fill:#eff6ff,stroke:#2563eb,color:#1e3a8a,stroke-width:1.5px
    classDef decisao fill:#fef3c7,stroke:#d97706,color:#78350f,stroke-width:1.5px
    classDef banco fill:#d1fae5,stroke:#059669,color:#064e3b,stroke-width:1.5px
    classDef sucesso fill:#ecfdf5,stroke:#059669,color:#064e3b,stroke-width:2px
    classDef falha fill:#fee2e2,stroke:#dc2626,color:#7f1d1d,stroke-width:1.5px

    class INI,FILA,HOOK terminal
    class D_CIA,D_TOK,D_ENT decisao
    class DB_ERR,DB_OK,DB_LIMBO,DB_FAIL banco
    class ENV,FIM_OK sucesso
    class REG_ERR,FIM_R1,FIM_R2,FIM_R3 falha
```

**Legenda de formas (ISO 5807):** `(["..."])` cápsula = início e fim de cada caminho · `[["..."]]` borda dupla = fila/robô automatizado · `{"..."}` losango = decisão · `["..."]` retângulo = processamento · `[("...")]` cilindro = gravação no `SQL Server` · `[/"..."/]` paralelogramo = saída de mensagem no WhatsApp.

---

## 4. Matriz de Correlação — Sintoma, Causa Técnica e Evidência

Todos os códigos, etapas, status e chamados abaixo refletem fielmente o contrato da tabela `fato_incidentes_emissao` e os `30` registros simulados de [`base-incidentes-emissao.csv`](../03-dados-e-indicadores/base-incidentes-emissao.csv).

| Etapa (`etapa_falha`) | Sintoma percebido pelo cliente | Causa técnica provável (`codigo_erro_api`) | `status_whatsapp` observado | Evidência para investigação (Log / SQL) | Exemplos na base CSV simulada |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Pagamento` | Compra aprovada no app do banco, mas pedido segue "Em análise" por horas. | `NONE` *(atraso de callback ou conciliação antifraude sem erro HTTP explícito)* | `Read`, `Delivered` ou `Sent` *(após destravamento)* | Diferença elevada entre horário da captura no gateway e entrada na fila no `SQL Server`. | `INC-2026-004` (`PED-98431`), `INC-2026-011`, `INC-2026-025` |
| `Fila_Emissao` | Pagamento confirmado, mas código localizador demora a sair em horário de pico. | `NONE` *(acúmulo de mensagens / atraso de leitura nos workers internos)* | `Delivered` ou `Read` *(após vazão da fila)* | Métrica de profundidade da fila acima do normal; ausência de erro de API externa. | `INC-2026-003` (`PED-98425`), `INC-2026-008`, `INC-2026-015` |
| `Fila_Emissao` | Demora acima do normal para emitir; worker sofre falha transitória ao consumir item. | `HTTP_504_TIMEOUT` *(timeout na chamada iniciada pelo worker da fila)* | `Sent` ou `Read` *(após retentativa)* | Log do worker com `504 Gateway Timeout` seguido de reenfileiramento. | `INC-2026-013` (`PED-98495`), `INC-2026-027` (`PED-98571`) |
| `Retorno_API` | Cartão com pré-autorização e nenhuma mensagem recebida; reserva ainda sem localizador. | `HTTP_504_TIMEOUT` *(API da companhia aérea não respondeu dentro do limite)* | `Nao_Disparado` (`3` casos) ou `Delivered` (`1` pós-reprocesso) | Registro sem localizador no banco no instante da falha + log HTTP `504` no `Motor_Emissao`. | `INC-2026-001` (`PED-98412`), `INC-2026-005`, `INC-2026-010`, `INC-2026-022` |
| `Retorno_API` | Compra concluída, mas emissão aguarda tarifa voltar ao teto cotado. | `ERR_CIA_AEREA_TARIFA` *(oscilação tarifária entre checkout e tentativa de emissão)* | `Sent`, `Read` ou `Delivered` *(após atuação do motor/emissão)* | Retorno JSON da cia aérea informando tarifa/pontuação acima do teto cotado. | `INC-2026-006` (`PED-98448`), `INC-2026-012`, `INC-2026-024`, `INC-2026-028` |
| `Disparo_WhatsApp` | **Limbo:** cliente entra em contato aflito achando que não tem passagem, mas bilhete já está emitido. | `WEBHOOK_401_UNAUTHORIZED` *(chave de acesso / token vencido no disparador)* | `Nao_Disparado` (`6` no limbo de `18/11/2026` — data simulada) ou `Delivered` (`1` pós-alerta em `23/11/2026` — data simulada) | `SQL Server` possui código localizador válido gravado, porém log do webhook registra `401 Unauthorized`. | `INC-2026-016` (`PED-98515`) a `INC-2026-021`, e `INC-2026-026` |
| `Disparo_WhatsApp` | Bilhete emitido, mas mensagem não chega no aparelho do passageiro. | `WPP_131026_UNDELIVERABLE` *(número sem WhatsApp, bloqueio ou restrição Meta)* | `Failed` (`6` casos) | Retorno de status da Meta com código `131026` e `status_whatsapp = 'Failed'`. | `INC-2026-002` (`PED-98419`), `INC-2026-009` (`PED-98467`), `INC-2026-029` |

### Resumo de Distribuição na Base Simulada (`Nov/2026` — 30 Incidentes)

- **Por `etapa_falha`:** `Disparo_WhatsApp` (`13`) · `Retorno_API` (`8`) · `Fila_Emissao` (`6`) · `Pagamento` (`3`).
- **Por `codigo_erro_api`:** `WEBHOOK_401_UNAUTHORIZED` (`7`) · `NONE` (`7`) · `HTTP_504_TIMEOUT` (`6`) · `WPP_131026_UNDELIVERABLE` (`6`) · `ERR_CIA_AEREA_TARIFA` (`4`).
- **Atenção aos `9` registros `Nao_Disparado`:** `6` são casos clássicos de **limbo** em `Disparo_WhatsApp` (`INC-2026-016` a `INC-2026-021`, onde o código localizador já existia) e `3` ficaram retidos antes da emissão em `Retorno_API` (`INC-2026-001`, `INC-2026-005` e `INC-2026-010`).
