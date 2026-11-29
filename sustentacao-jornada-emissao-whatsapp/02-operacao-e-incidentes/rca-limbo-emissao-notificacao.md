# Análise de Causa Raiz (RCA) — Chave de Acesso Vencida no WhatsApp

- **O que é uma Análise de Causa Raiz (RCA)?** É a investigação feita depois de um incidente relevante para **descobrir a raiz real do problema** e **mudar o processo em definitivo** para que o erro não se repita (em vez de apenas "apagar o incêndio").
- **Qual é este cenário simulado?** Este relatório analisa um evento fictício de portfólio (**`18/11/2026` — data simulada**) em que a **chave digital de acesso (token)** da integração com o WhatsApp venceu sem aviso, deixando **6 passagens já emitidas sem enviar o código localizador (`PNR` — *Passenger Name Record*)** até o primeiro passageiro (**`PAX`**) reclamar.

| Seção / Diagrama | Pergunta que responde |
| :--- | :--- |
| [Resumo Executivo](#1-resumo-executivo-do-incidente) | Qual foi o impacto exato em pedidos, janelas de voo e cumprimento de SLA (*Acordo de Nível de Serviço*)? |
| [Linha do Tempo Visual](#2-linha-do-tempo-do-incidente-18112026--data-simulada) | O que aconteceu passo a passo das `08:00` às `10:44`? |
| [Metodologia dos 5 Porquês](#3-análise-dos-5-porquês-cadeia-causal) | Qual sequência de falhas causou o estouro do prazo máximo `P1`? |
| [Causa Raiz Consolidada](#4-causa-raiz-técnica-e-organizacional) | Onde estavam as lacunas de arquitetura e de monitoramento? |
| [Plano Preventivo (Matriz 5W2H)](#5-plano-de-ação-preventiva--matriz-5w2h) | Quais ações definitivas foram implementadas, por quem e em qual prazo? |
| [Verificação de Eficácia Pós-RCA](#6-verificação-de-eficácia-pós-rca--o-caso-inc-2026-026) | Como o chamado simulado `INC-2026-026` comprovou a redução de 50% no tempo de resposta? |

---

## 1. Resumo Executivo do Incidente

| Campo | Detalhamento Oficial (Cenário Simulado) |
| :--- | :--- |
| **Data e Janela Simulada** | `18/11/2026` *(data fictícia)*, das `08:12:00` (1º pedido afetado) às `10:44:00` (conclusão do reenvio) |
| **Camada e Código de Falha** | `etapa_falha = 'Disparo_WhatsApp'` · `codigo_erro_api = 'WEBHOOK_401_UNAUTHORIZED'` |
| **Estado Registrado no Banco** | `status_whatsapp = 'Nao_Disparado'` *(6 pedidos com código localizador emitido retidos no limbo)* |
| **Time Responsável** | `Integracoes_API` *(em conjunto com `Sustentacao_N1` na triagem e contingência)* |
| **Volume Impactado** | **6 pedidos** (`INC-2026-016` a `INC-2026-021` · `PED-98515` a `PED-98533`) |
| **Impacto nos Prazos (SLA)** | **2 violações `P1`** (`INC-2026-016` e `INC-2026-017` levaram `84 min` vs. meta de `60 min`); os `4` chamados `P2`–`P4` cumpriram o prazo |
| **Impacto no Embarque (`PAX`)** | **Zero perda de embarque (*no-show*)**, mas alta ansiedade nos passageiros `P1` e acionamento manual evitável |

### Pedidos Afetados em `18/11/2026` — Data Simulada (`base-incidentes-emissao.csv`)

| `id_chamado` | `id_pedido` | `data_abertura` | `data_resolucao` | Duração Real | `horas_ate_embarque` | `severidade` | Meta SLA | `sla_atingido` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `INC-2026-016` | `PED-98515` | `08:12:00` | `09:36:00` | **84 min** *(1,40 h)* | `4h` | **P1** | `60 min` | 🔴 **Nao** *(+24 min)* |
| `INC-2026-017` | `PED-98518` | `08:18:00` | `09:42:00` | **84 min** *(1,40 h)* | `5h` | **P1** | `60 min` | 🔴 **Nao** *(+24 min)* |
| `INC-2026-018` | `PED-98521` | `08:25:00` | `10:10:00` | **105 min** *(1,75 h)* | `11h` | **P2** | `120 min` | 🟢 **Sim** |
| `INC-2026-019` | `PED-98524` | `08:34:00` | `10:22:00` | **108 min** *(1,80 h)* | `16h` | **P2** | `120 min` | 🟢 **Sim** |
| `INC-2026-020` | `PED-98529` | `08:45:00` | `10:35:00` | **110 min** *(1,83 h)* | `38h` | **P3** | `240 min` | 🟢 **Sim** |
| `INC-2026-021` | `PED-98533` | `09:02:00` | `10:44:00` | **102 min** *(1,70 h)* | `84h` | **P4** | `480 min` | 🟢 **Sim** |

---

## 2. Linha do Tempo do Incidente (`18/11/2026` — Data Simulada)

```mermaid
flowchart TD
  T0(["08:00 · Chave WhatsApp vence"]) --> T1["08:12 a 09:02 · 6 envios barrados (401)"]
  T1 --> T2(["09:05 · PAX P1 reclama no suporte"])
  T2 --> T3[("09:10 · Query SQL acha 6 no limbo")]
  T3 --> T4["09:28 · Chave renovada no Cofre"]
  T4 --> T5[/"09:36 a 09:42 · Reenvia voos P1"/]
  T5 --> T6(["10:44 · Conclui reenvio P2 a P4"])

  classDef falha fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d;
  classDef alerta fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f;
  classDef banco fill:#ede9fe,stroke:#6d28d9,stroke-width:2px,color:#4c1d95;
  classDef ok fill:#dcfce7,stroke:#15803d,stroke-width:2px,color:#14532d;

  class T0,T1 falha;
  class T2 alerta;
  class T3 banco;
  class T4,T5,T6 ok;
```

| Horário | Evento registrado | Responsável / Camada |
| :---: | :--- | :--- |
| `08:00` | Expiração automática da chave temporária de acesso (token) da API do WhatsApp. | Cofre de Segredos |
| `08:12` | `PED-98515` (`P1`, voo em `4h`) gera o código localizador, mas falha no envio (`INC-2026-016`). | `Disparo_WhatsApp` |
| `08:18–09:02` | Mais `5` passagens emitidas (`PED-98518` a `PED-98533`) acumulam `status_whatsapp = 'Nao_Disparado'`. | `Disparo_WhatsApp` |
| `09:05` | Descoberta **reativa**: passageiro (`PAX`) do `PED-98515` aciona o suporte cobrando o localizador. | `Sustentacao_N1` |
| `09:12` | Triagem confirma `WEBHOOK_401_UNAUTHORIZED` em lote e aciona `Integracoes_API`. | `Sustentacao_N1` → `Integracoes_API` |
| `09:28` | Renovação da chave no Cofre de Segredos e confirmação de resposta `HTTP 200`. | `Integracoes_API` |
| `09:36–09:42` | Envio concluído para os dois casos `P1` (`84 min` totais — atraso de `+24 min` sobre a meta). | `Integracoes_API` |
| `10:10–10:44` | Reenvio ordenado por `horas_ate_embarque` encerra `P2`, `P3` e `P4` dentro do prazo. | `Integracoes_API` |

---

## 3. Análise dos 5 Porquês (Cadeia Causal)

```mermaid
flowchart TD
  E0(["Efeito: 2 voos P1 levaram 84 min"]) --> P1["1. Descoberta demorou 53 min"]
  P1 --> P2["2. Erro 401 não gerou alerta"]
  P2 --> P3["3. Banco não vigiava Nao_Disparado"]
  P3 --> P4["4. Chave vencia a cada 60 dias"]
  P4 --> RZ(["Raiz: Sem alerta e renovação auto"])

  classDef efeito fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d;
  classDef cadeia fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f;
  classDef raiz fill:#dbeafe,stroke:#1d4ed8,stroke-width:2px,color:#1e3a8a;

  class E0 efeito;
  class P1,P2,P3,P4 cadeia;
  class RZ raiz;
```

**Legenda:** 🟥 vermelho = impacto no cliente (`PAX`) · 🟨 amarelo = elos intermediários · 🟦 azul = causa raiz do processo.

> 💡 **Nota de estudo — Como usar 5 Porquês + 5W2H sem "caça às bruxas" (*Blameless RCA*):**
> Um bom RCA nunca termina em *"porque alguém esqueceu de renovar o token"*. Na engenharia de confiabilidade (SRE), pessoas falham se o sistema depender de memória humana: os **5 Porquês** expõem a falha arquitetural (ausência de rotação e de alerta), e a matriz **5W2H** transforma cada lacuna em automação com dono e prazo claros.

---

## 4. Causa Raiz Técnica e Organizacional

| Dimensão | Diagnóstico da Causa Raiz |
| :--- | :--- |
| **Causa Raiz Técnica** | Uso de *Bearer Token* com expiração estática sem rotina automática de *refresh* no Cofre de Segredos e sem fila *Dead-Letter (DLQ)* para retenção e reenvio automático após `HTTP 401`. |
| **Causa Raiz de Observabilidade** | Cegueira de monitoramento assíncrono: não existia alerta proativo cruzando *"pedido com PNR gravado no `SQL Server` há mais de 5 minutos"* com `status_whatsapp = 'Nao_Disparado'`. |

---

## 5. Plano de Ação Preventiva — Matriz 5W2H

| O quê (*What*) | Por quê (*Why*) | Onde (*Where*) | Quem (*Who*) | Quando (*When*) | Como (*How*) | Quanto (*How Much*) | Status |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :---: |
| **1. Alerta proativo de HTTP 401/403 e Limbo SQL** | Detectar quebras de autenticação em `< 2 min`, antes da reclamação do passageiro. | Observabilidade + `SQL Server` | `Sustentacao_N1` & `Integracoes_API` | `20/11/2026` | Regra disparando alerta imediato no 1º `401` + job executando a Consulta 1B a cada `5 min`. | Sem custo adicional (stack interna) | ✅ Concluído |
| **2. Fila Dead-Letter (DLQ) com replay ordenado** | Evitar perda de eventos e drenar `P1` primeiro após restaurar o token. | Disparador Webhook HSM | `Integracoes_API` | `21/11/2026` | Retenção automática de falhas `401/5xx` e reprocessamento com `ORDER BY horas_ate_embarque ASC`. | `16h` de engenharia | ✅ Concluído |
| **3. System User Token + alerta de TTL no Cofre** | Eliminar expiração surpresa de credenciais de produção na Meta. | Cofre de Segredos / WABA Meta | `Integracoes_API` | `25/11/2026` | Migração para token de sistema com rotação automatizada e aviso `15 dias` antes do vencimento. | Sem custo adicional | ✅ Concluído |
| **4. Caso de teste de expiração/reativação no QA** | Impedir regressões em mudanças futuras no conector WhatsApp. | Suite de Homologação | QA & Sustentação | `22/11/2026` | Inclusão dos cenários de token inválido e não exposição de segredos em [`checklist-homologacao-fluxo.md`](../04-qualidade-e-documentacao/checklist-homologacao-fluxo.md). | `4h` de documentação e QA | ✅ Concluído |

---

## 6. Verificação de Eficácia Pós-RCA — O Caso `INC-2026-026`

Cinco dias após o incidente, em **`23/11/2026` às `07:40`**, uma revogação pontual de permissão durante janela administrativa gerou um novo `WEBHOOK_401_UNAUTHORIZED` no pedido **`PED-98564`** (`INC-2026-026`, voo crítico `P1` com apenas **`3 horas`** até o embarque).

Graças às ações `1` e `2` já implantadas em produção, o comportamento operacional mudou radicalmente:

| Indicador Comparativo | Antes do RCA (`18/11/2026` — `INC-2026-016` / `017`) | Depois do RCA (`23/11/2026` — `INC-2026-026`) | Evolução Comprovada |
| :--- | :---: | :---: | :--- |
| **Forma de detecção** | Reativa *(reclamação do cliente após `53 min`)* | **Proativa** *(alerta automático no 1º `HTTP 401`)* | Fim da cegueira silenciosa |
| **Janela até o voo (`horas_ate_embarque`)** | `4h` e `5h` (`P1`) | **`3h` (`P1`)** | Cenário ainda mais crítico |
| **Tempo total de resolução** | `84 min` *(1,40 h)* | **`42 min`** *(0,70 h — `07:40` às `08:22`)* | **Redução de 50% no MTTR** |
| **Status final no WhatsApp** | `Nao_Disparado` *(no registro da falha)* | **`Delivered`** *(confirmado após replay da DLQ)* | Entrega automatizada confirmada |
| **Cumprimento do SLA `P1` (`<= 60 min`)** | 🔴 `Nao` *(estouro de +24 min)* | 🟢 **`Sim`** *(18 min de folga dentro da meta)* | **100% de eficácia comprovada** |
