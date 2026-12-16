# Especificação do Painel de Indicadores no Power BI — Sustentação da Jornada WhatsApp

Este documento especifica a modelagem dimensional (Star Schema), o catálogo de medidas DAX e o layout visual de duas páginas no Power BI para monitorar a emissão e entrega de passagens aéreas via WhatsApp a partir de `base-incidentes-emissao.csv` (`30` incidentes registrados em novembro/2026).

> **Síntese Executiva do Período (Regra de Abertura — Edward Tufte):**
> - **O que aconteceu:** Em novembro/2026 ocorreram **30 incidentes** (`INC-2026-001` a `INC-2026-030`), com **MTTR geral de 2,61 h** (`156,5 min`) e **80,00% de cumprimento de SLA** (`24` no prazo vs. `6` estourados — abaixo da meta corporativa de `95,00%`).
> - **Onde está o gargalo:** Os voos críticos **P1 (`<= 6h` até o embarque)** caíram para **62,50% de SLA** (`3` estouros em `8` chamados), puxados pela expiração da chave de acesso (token) `WEBHOOK_401_UNAUTHORIZED` em **18/11/2026 (data simulada)**, que travou **6 bilhetes já emitidos no Limbo Pós-Emissão** (`INC-2026-016` a `INC-2026-021`).
> - **O que funcionou e próximo passo:** Após a rotação automática do token aplicada em **18/11**, o evento recorrente de **23/11 (`INC-2026-026`, P1, 3h para embarque)** já convergiu para `Delivered` em `42 min` (`SLA = Sim`). A prioridade agora é atacar `HTTP_504_TIMEOUT` (`3` dos `6` estouros de SLA) no `Motor_Emissao`.

### Prévia Visual Espelhada no GitHub + Painel Interativo Web

Para permitir consulta visual imediata no GitHub e em qualquer sistema operacional (inclusive macOS, sem depender do instalador do Power BI Desktop), o script [`gerar_painel_bi.py`](gerar_painel_bi.py) lê [`base-incidentes-emissao.csv`](base-incidentes-emissao.csv) e gera automaticamente:
- **Prévia vetorial abaixo (`imagens/painel-resumo-bi.svg`):** renderizada nativamente pelo GitHub;
- **[Painel Interativo com Filtros, aberto no navegador](https://letsprown-code.github.io/crossover/sustentacao-jornada-emissao-whatsapp/03-dados-e-indicadores/painel-interativo.html):** dashboard web autônomo com filtros clicáveis por `severidade`, `etapa_falha`, `codigo_erro_api` e `time_responsavel`. O código está em [`painel-interativo.html`](painel-interativo.html).

![Painel Executivo e Operacional — Sustentação WhatsApp](imagens/painel-resumo-bi.svg)

---

## 1. Passo 0 — Perguntas de Negócio → KPIs (Resultado Esperado → Dado que Comprova)

Seguindo o método de **Edward Tufte** (*mostrar números sem enfeite e sempre ao lado de uma referência*), nenhum gráfico entra no painel sem responder a uma decisão concreta de gestão ou operação:

| Público | Pergunta de Negócio | Resultado Esperado (Meta) | KPI no Painel | Valor Atual (Nov/2026) | Ação Disparada quando Fora da Meta |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Executivo** | Estamos resolvendo falhas dentro do acordo de nível de serviço? | **SLA Compliance >= 95,00%** | `SLA Compliance %` | **80,00%** (`24/30`) | Revisar capacidade e automação de retentativa nos times ofensores (`Motor_Emissao` e `Integracoes_API`). |
| **Executivo** | Quanto tempo, em média, um passageiro afetado espera pela solução? | **MTTR <= Meta da Severidade** (`P1 <= 1h`, `P2 <= 2h`) | `MTTR Horas` / `MTTR Minutos` | **2,61 h** (`156,5 min`) | Auditar etapas com maior retenção (`Fila_Emissao` e `Pagamento` sem erro de API somam `282,9 min` de MTTR). |
| **Executivo / Produto** | Qual parcela dos incidentes compromete a entrega efetiva no WhatsApp? | **Falha de Entrega <= 15,00%** | `Taxa Falha WhatsApp %` | **50,00%** (`15/30`: `9 Nao_Disparado` + `6 Failed`) | Separar falha sistêmica de disparo (`WEBHOOK_401`) de falha cadastral/opt-in (`WPP_131026_UNDELIVERABLE`). |
| **Operação N1/N2** | Há passageiros com bilhete emitido, mas sem receber o localizador no WhatsApp? | **Zero pedidos no Limbo** (`0`) | `Pedidos no Limbo Pos-Emissao` | **6 pedidos** (`INC-2026-016` a `021`) | Executar reprocessamento do webhook ou envio ativo via template HSM contingencial. |
| **Operação N1/N2** | Quantos chamados envolvem risco imediato de perda de voo (`no-show`)? | **100% dos P1 resolvidos em <= 60 min** | `Incidentes Embarque Critico <=6h` | **8 chamados** (`SLA = 62,50%`) | Priorizar fila por `horas_ate_embarque ASC` e acionar transbordo humano imediato acima de `30 min`. |
| **Engenharia** | Qual integração externa mais quebra a jornada pós-compra? | **Erros 401 = 0** e **Timeouts < 5%** | Ranking por `codigo_erro_api` | `WEBHOOK_401` (**7**) e `HTTP_504` (**6**) | Implementar renovação preventiva de OAuth token e *circuit breaker* com fila assíncrona na cia aérea. |

---

## 2. Modelo Dimensional (Star Schema)

Mesmo partindo de um arquivo plano (`base-incidentes-emissao.csv`), modelamos o Power BI em **Esquema Estrela (Star Schema)**. Separar atributos descritivos em tabelas dimensão reduz o uso de memória na engine colunar **VertiPaq**, elimina *auto-exist* indesejado e garante que medidas DAX com `ALL()` ou `DIVIDE()` filtrem de forma previsível.

### Diagrama Entidade-Relacionamento (Mermaid)

```mermaid
erDiagram
    dim_calendario ||--o{ fato_incidentes_emissao : "data (1:N)"
    dim_severidade_sla ||--o{ fato_incidentes_emissao : "severidade (1:N)"
    dim_erro_api ||--o{ fato_incidentes_emissao : "codigo_erro_api (1:N)"
    dim_time ||--o{ fato_incidentes_emissao : "time_responsavel (1:N)"

    fato_incidentes_emissao {
        varchar id_chamado PK
        varchar id_pedido
        date fk_data_abertura FK
        datetime data_abertura
        datetime data_resolucao
        int duracao_minutos
        int horas_ate_embarque
        varchar janela_embarque
        varchar severidade FK
        varchar etapa_falha
        varchar codigo_erro_api FK
        varchar status_whatsapp
        varchar time_responsavel FK
        varchar sla_atingido
    }

    dim_calendario {
        date data PK
        int ano
        int mes_num
        varchar mes_nome
        int dia
        varchar dia_semana
        int semana_mes
        varchar marco_operacional
    }

    dim_severidade_sla {
        varchar severidade PK
        int ordem_severidade
        varchar descricao_urgencia
        varchar regra_janela_embarque
        int meta_sla_minutos
        decimal meta_sla_horas
    }

    dim_erro_api {
        varchar codigo_erro_api PK
        varchar categoria_falha
        varchar camada_sistema
        varchar acao_contorno_padrao
        bit eh_falha_integracao
    }

    dim_time {
        varchar time_responsavel PK
        varchar nivel_escalonamento
        varchar canal_acionamento
        varchar escopo_atuacao
    }
```

### Contrato Arquitetural do Modelo

- **Grão da Tabela Fato (`fato_incidentes_emissao`):** 1 linha por chamado único de incidente (`id_chamado`), associado a um pedido de emissão (`id_pedido`). Total atual: `30 linhas`.
- **Colunas Calculadas no Power Query (M) na Carga da Fato:**
  - `fk_data_abertura`: extração apenas da data (`Date.From([data_abertura])`) para ligar à `dim_calendario` sem inflar a cardinalidade com horas/minutos.
  - `duracao_minutos`: diferença exata `Duration.TotalMinutes([data_resolucao] - [data_abertura])` pré-calculada na carga para compressão máxima no VertiPaq.
  - `janela_embarque`: faixa operacional derivada de `horas_ate_embarque` (`Imediato (0-6h)`, `Crítico (7-24h)`, `Curto Prazo (25-72h)`, `Planejado (>72h)`).

| Relacionamento | Chave (1 → N) | Cardinalidade | Direção do Filtro | Regra de Modelagem |
| :--- | :--- | :--- | :--- | :--- |
| `dim_calendario` → `fato_incidentes_emissao` | `data` → `fk_data_abertura` | `1 : *` (Um para Muitos) | Única (`Dim → Fato`) | Marcada como *Tabela de Datas* oficial; coluna `marco_operacional` destaca `18/11/2026 (Incidente + Fix Token 401)`. |
| `dim_severidade_sla` → `fato_incidentes_emissao` | `severidade` → `severidade` | `1 : *` (Um para Muitos) | Única (`Dim → Fato`) | Armazena as metas oficiais (`P1=60m/1h`, `P2=120m/2h`, `P3=240m/4h`, `P4=480m/8h`) para comparação direta nos visuais. |
| `dim_erro_api` → `fato_incidentes_emissao` | `codigo_erro_api` → `codigo_erro_api` | `1 : *` (Um para Muitos) | Única (`Dim → Fato`) | Flag `eh_falha_integracao = TRUE` quando `codigo_erro_api <> "NONE"` (`23` de `30` registros). |
| `dim_time` → `fato_incidentes_emissao` | `time_responsavel` → `time_responsavel` | `1 : *` (Um para Muitos) | Única (`Dim → Fato`) | Classifica escalonamento N1 (`Sustentacao_N1`, `Atendimento_Humano`) vs. N2/Engenharia (`Motor_Emissao`, `Integracoes_API`). |

---

## 3. Catálogo de Medidas DAX Prontas (com Validação na Base de 30 Registros)

Todas as medidas devem ser criadas em uma tabela dedicada `_Medidas` (sem colunas de dados) para manter organização no painel de campos.

### Resumo de Conferência (Auditoria Cruzada CSV × SQL × DAX)

| Medida DAX | Formato | Valor Geral (30 linhas) | Quebra / Detalhe Verificado na Base |
| :--- | :--- | :--- | :--- |
| `[Total Incidentes]` | `#.##0` | **30** | `Disparo_WhatsApp` (`13`), `Retorno_API` (`8`), `Fila_Emissao` (`6`), `Pagamento` (`3`) |
| `[Pedidos no Limbo Pos-Emissao]` | `#.##0` | **6** | `INC-2026-016` a `INC-2026-021` (todos de `18/11`, `WEBHOOK_401_UNAUTHORIZED`) |
| `[Pedidos Nao Disparados Total]` | `#.##0` | **9** | `6` Limbo Pós-Emissão + `3` Retidos Pré-Emissão (`INC-2026-001`, `005`, `010` em `Retorno_API`) |
| `[MTTR Minutos]` | `#.##0,0` | **156,5 min** | `P1: 56,9` \| `P2: 104,2` \| `P3: 185,0` \| `P4: 334,5` |
| `[MTTR Horas]` | `#.##0,00` | **2,61 h** | `P1: 0,95 h` \| `P2: 1,74 h` \| `P3: 3,08 h` \| `P4: 5,57 h` |
| `[SLA Compliance %]` | `0,00%` | **80,00%** | `24 Sim` e `6 Nao` (`P1: 62,50%` \| `P2: 88,89%` \| `P3: 85,71%` \| `P4: 83,33%`) |
| `[Taxa Falha WhatsApp %]` | `0,00%` | **50,00%** | `15` falhas/não entregues (`9 Nao_Disparado` + `6 Failed`) sobre `30` chamados |
| `[Incidentes Embarque Critico <=6h]` | `#.##0` | **8** | `26,67%` do volume total; todos classificados como `P1` (`5` no SLA, `3` estourados) |

---

### Código DAX e Notas de Estudo

#### 3.1. Volume e Diagnóstico de Limbo

```dax
Total Incidentes = 
COUNTROWS ( fato_incidentes_emissao )
```

```dax
Pedidos Nao Disparados Total = 
CALCULATE (
    [Total Incidentes],
    KEEPFILTERS ( fato_incidentes_emissao[status_whatsapp] = "Nao_Disparado" )
)
```

```dax
Pedidos no Limbo Pos-Emissao = 
CALCULATE (
    [Total Incidentes],
    KEEPFILTERS ( fato_incidentes_emissao[etapa_falha] = "Disparo_WhatsApp" ),
    KEEPFILTERS ( fato_incidentes_emissao[status_whatsapp] = "Nao_Disparado" )
)
```

> **Nota de Estudo (`CALCULATE` + `KEEPFILTERS`):**
> Usar `CALCULATE` modifica o contexto de filtro para contar apenas os registros que atendem às condições. Envolver o predicado em `KEEPFILTERS` evita que a medida sobrescreva silenciosamente um filtro externo da página: se o analista filtrar `etapa_falha = "Retorno_API"` em uma matriz, `[Pedidos no Limbo Pos-Emissao]` retornará `BLANK` (`0`) naquela linha em vez de repetir o número `6` em todas as etapas!

| Validação nos 30 Registros | `[Total Incidentes]` | `[Pedidos Nao Disparados Total]` | `[Pedidos no Limbo Pos-Emissao]` |
| :--- | :---: | :---: | :---: |
| `Disparo_WhatsApp` | `13` | `6` | **6** |
| `Retorno_API` | `8` | `3` | `0` |
| `Fila_Emissao` | `6` | `0` | `0` |
| `Pagamento` | `3` | `0` | `0` |
| **Total Geral** | **30** | **9** | **6** |

---

#### 3.2. Tempo Médio de Resolução (`MTTR Minutos` e `MTTR Horas`)

```dax
MTTR Minutos = 
AVERAGEX (
    fato_incidentes_emissao,
    DATEDIFF (
        fato_incidentes_emissao[data_abertura],
        fato_incidentes_emissao[data_resolucao],
        MINUTE
    )
)
```

```dax
MTTR Horas = 
DIVIDE ( [MTTR Minutos], 60, 0 )
```

> **Nota de Estudo (`AVERAGEX` + `DATEDIFF(..., MINUTE)` vs. `AVERAGE`):**
> - Caso a coluna `duracao_minutos` já tenha sido materializada no Power Query, `AVERAGE ( fato_incidentes_emissao[duracao_minutos] )` entrega exatamente o mesmo resultado com ainda menos CPU.
> - Quando calculado dinamicamente em DAX, `AVERAGEX` itera linha a linha sobre a tabela filtrada, calcula os minutos exatos com `DATEDIFF(..., MINUTE)` e tira a média aritmética simples. Jamais use `DATEDIFF(..., HOUR)` para MTTR, pois ele trunca frações de hora e distorce SLAs curtos de `P1` (`60 min`).

| Severidade | Chamados | Meta SLA | `[MTTR Minutos]` | `[MTTR Horas]` | Folga Média vs. Meta |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **P1** (`<= 6h`) | `8` | `60 min` (`1,00 h`) | **56,9 min** | **0,95 h** | `+3,1 min` (margem estreita!) |
| **P2** (`7-24h`) | `9` | `120 min` (`2,00 h`) | **104,2 min** | **1,74 h** | `+15,8 min` |
| **P3** (`25-72h`) | `7` | `240 min` (`4,00 h`) | **185,0 min** | **3,08 h** | `+55,0 min` |
| **P4** (`> 72h`) | `6` | `480 min` (`8,00 h`) | **334,5 min** | **5,57 h** | `+145,5 min` |
| **Total Geral** | **30** | — | **156,5 min** | **2,61 h** | — |

---

#### 3.3. Cumprimento de SLA, Falha no WhatsApp e Risco Crítico de Embarque

```dax
Incidentes no SLA = 
CALCULATE (
    [Total Incidentes],
    KEEPFILTERS ( fato_incidentes_emissao[sla_atingido] = "Sim" )
)
```

```dax
SLA Compliance % = 
DIVIDE (
    [Incidentes no SLA],
    [Total Incidentes],
    0
)
```

```dax
Taxa Falha WhatsApp % = 
VAR _FalhasEntrega =
    CALCULATE (
        [Total Incidentes],
        KEEPFILTERS (
            fato_incidentes_emissao[status_whatsapp] IN { "Failed", "Nao_Disparado" }
        )
    )
RETURN
    DIVIDE ( _FalhasEntrega, [Total Incidentes], 0 )
```

```dax
Incidentes Embarque Critico <=6h = 
CALCULATE (
    [Total Incidentes],
    KEEPFILTERS ( fato_incidentes_emissao[horas_ate_embarque] <= 6 )
)
```

> **Nota de Estudo (`DIVIDE` seguro e operador `IN`):**
> - Em DAX, prefira `DIVIDE ( Numerador, Denominador, 0 )` ao operador `/`: ele trata divisão por zero nativamente sem precisar de blocos `IF ( [Total] = 0, ... )`, gerando um plano de consulta mais rápido na *Formula Engine*.
> - O operador `IN { "Failed", "Nao_Disparado" }` agrupa de forma limpa os dois estados em que o passageiro **não recebeu** o bilhete no WhatsApp (`6` rejeitados pela API/aparelho + `9` sequer disparados = `15` de `30`, ou `50,00%`).

| Indicador | Numerador | Denominador | Resultado Exato | Chamados Críticos Associados |
| :--- | :---: | :---: | :---: | :--- |
| `[SLA Compliance %]` | `24` (`Sim`) | `30` | **80,00%** | Estouros (`6`): `INC-2026-005`, `010`, `013`, `016`, `017`, `025` |
| `[Taxa Falha WhatsApp %]` | `15` (`9 Nao_Disparado` + `6 Failed`) | `30` | **50,00%** | Entregues/enviados (`15`): `7 Delivered`, `5 Read`, `3 Sent` |
| `[Incidentes Embarque Critico <=6h]` | `8` (`horas_ate_embarque <= 6`) | `30` (`26,67%`) | **8** | `INC-2026-001`, `005`, `009`, `015`, `016`, `017`, `022`, `026` |

---

## 4. Wireframes Visuais das 2 Páginas (Princípios de Edward Tufte)

### Regras Visuais Obrigatórias Aplicadas ao Layout
1. **Zero *Chartjunk*:** proibido usar gráficos 3D, velocímetros (*gauges*), fundos escuros degradês ou gráficos de pizza/rosca com 5 fatias (substituídos por barras horizontais ordenadas com rótulo direto).
2. **Nenhum número solto:** todo cartão principal exibe o valor realizado **ao lado da meta** e do desvio.
3. **Uso cirúrgico de cor (pré-atentivo):** cinza neutro (`#64748B`) para contexto, azul petróleo (`#0F4C81`) para séries normais e vermelho alerta (`#DC2626`) **exclusivamente** para estouro de SLA (`Nao`), Limbo Pós-Emissão e risco de embarque `<= 6h`.
4. **Anotação de causa e efeito na linha do tempo:** eventos técnicos relevantes são anotados diretamente sobre o eixo temporal para explicar picos sem depender de reunião oral.

---

### Página 1: Visão Executiva — Saúde da Jornada e SLAs

**Objetivo:** responder em menos de 10 segundos para lideranças de Operações, Produto e Engenharia se os SLAs estão saudáveis, qual severidade está sofrendo e se a correção estrutural de `18/11/2026` estabilizou a operação.

```mermaid
flowchart TB
    subgraph HEADER1["TOPO — Cabecalho Executivo + Filtros Globais (Data | Severidade | Time Responsavel)"]
        direction LR
        K1["KPI 1: Total Incidentes | 30 chamados | Pico: 6 em 18/11"]
        K2["KPI 2: SLA Compliance % | 80,00% vs Meta 95,00% (-15,00 p.p.)"]
        K3["KPI 3: MTTR Geral | 2,61 h (156,5 min) | P1 em 0,95 h vs Meta 1,00 h"]
        K4["KPI 4: Taxa Falha WhatsApp | 50,00% (15/30) vs Meta <= 15,00%"]
    end

    subgraph MEIO1["LINHA CENTRAL — Evolucao Temporal com Marco de Engenharia + Comparativo Real vs Meta"]
        direction LR
        G1["Grafico de Linha Diaria (02/11 a 26/11): Volume de Incidentes e Estouros de SLA | Anotacao em 18/11: Surto Token 401 (6 casos) + Deploy Auto-Refresh | Prova em 23/11 (INC-2026-026): Delivered no SLA (42 min)"]
        G2["Grafico de Barras Horizontais com Linha de Meta (Bullet): SLA % e MTTR Horas por Severidade (P1: 62,50% | P2: 88,89% | P3: 85,71% | P4: 83,33%)"]
    end

    subgraph BASE1["RODAPE ANALITICO — Onde a Jornada Quebra e Quem Resolve"]
        direction LR
        G3["Barras Horizontais Ordenadas: Incidentes por Etapa da Falha | Disparo_WhatsApp: 13 (43,3%) | Retorno_API: 8 (26,7%) | Fila_Emissao: 6 (20,0%) | Pagamento: 3 (10,0%)"]
        G4["Tabela Resumo por Time Responsavel: Chamados | MTTR Horas | Estouros SLA | SLA % | Motor_Emissao (10 | 3 Nao) | Integracoes_API (7 | 2 Nao) | Sustentacao_N1 (7 | 1 Nao) | Atendimento_Humano (6 | 0 Nao)"]
    end

    HEADER1 --> MEIO1 --> BASE1
```

#### Especificação dos Visuais da Página 1

| Bloco | Tipo de Visual no Power BI | Eixo / Linhas | Medidas Exibidas | Destaque Analítico (Tufte) |
| :--- | :--- | :--- | :--- | :--- |
| **Topo (4 Cartões)** | *New Card Visual* com subtítulo de referência | — | `[Total Incidentes]`, `[SLA Compliance %]`, `[MTTR Horas]`, `[Taxa Falha WhatsApp %]` | Subtítulo fixo comparando com a meta (`Meta SLA: 95%`, `Meta Falha WPP: <=15%`). |
| **Centro-Esquerda (60% largura)** | Gráfico de Linhas e Colunas Agrupadas | `dim_calendario[data]` | Coluna: `[Total Incidentes]` \| Linha: `[SLA Compliance %]` | **Linha constante vertical em `18/11/2026`** com rótulo *"Expiração Token Webhook 401 (6 chamados) + Deploy Rotação Automática"*, conectando visualmente o pico de `18/11` à estabilização em `19/11–26/11`. |
| **Centro-Direita (40% largura)** | Gráfico de Barras Agrupadas + Linha de Referência | `dim_severidade_sla[severidade]` (`P1` a `P4`) | `[MTTR Horas]` vs. `dim_severidade_sla[meta_sla_horas]` + rótulo de `[SLA Compliance %]` | Evidencia de imediato o paradoxo operacional: `P1` tem média de `0,95 h` (`< 1h`), mas **estourou o SLA em 37,5% dos casos** (`62,50%` compliance). |
| **Base-Esquerda (45% largura)** | Gráfico de Barras Horizontais | `fato_incidentes_emissao[etapa_falha]` | `[Total Incidentes]` e `% do Total` | Mostra que `Disparo_WhatsApp` (`13`) e `Retorno_API` (`8`) concentram **70,00%** (`21/30`) de todos os incidentes. |
| **Base-Direita (55% largura)** | Matriz Limpa (sem bordas verticais) | `dim_time[time_responsavel]` | `[Total Incidentes]`, `[MTTR Horas]`, `Estouros SLA`, `[SLA Compliance %]` | Isola onde agir: `Atendimento_Humano` teve `100%` de SLA (`6/6`), enquanto `Motor_Emissao` (`70,00%`, `3` estouros) e `Integracoes_API` (`71,43%`, `2` estouros) concentram `5` dos `6` atrasos. |

---

### Página 2: Visão Operacional — Fila de Risco de Embarque, Limbo e Erros de API

**Objetivo:** servir como tela de comando para Sustentação N1/N2 triar passageiros prestes a perder o voo (`<= 6h`), esvaziar o Limbo Pós-Emissão e direcionar correções de API por código de erro.

```mermaid
flowchart TB
    subgraph HEADER2["TOPO OPERACIONAL — Segmentadores Rapidos (Janela de Embarque | Status WhatsApp | Etapa da Falha)"]
        direction LR
        O1["Alerta 1 (Vermelho): Pedidos no Limbo Pos-Emissao | 6 pedidos (Bilhete emitido sem WhatsApp)"]
        O2["Alerta 2: Total Nao_Disparado | 9 pedidos (6 Pos-Emissao + 3 Retidos em Retorno_API)"]
        O3["Alerta 3 (Vermelho): Embarque Imediato <= 6h | 8 chamados (3 com SLA estourado)"]
        O4["Alerta 4: Erros de Integracao Ativos | 23 de 30 chamados (76,67% com codigo <> NONE)"]
    end

    subgraph MEIO2["DIAGNOSTICO TATICO — Matriz de Risco de Embarque x Causa Tecnica"]
        direction LR
        M1["Matriz de Calor (Heatmap Suave): Janela de Embarque x Etapa da Falha | Imediato 0-6h: 8 (4 Disparo_WPP, 3 Retorno_API, 1 Fila) | Critico 7-24h: 9 | Curto Prazo 25-72h: 7 | Planejado >72h: 6"]
        M2["Barras Horizontais (Pareto de API): codigo_erro_api | WEBHOOK_401: 7 (23,3%) | NONE: 7 (23,3%) | HTTP_504: 6 (20,0%) | WPP_131026: 6 (20,0%) | ERR_TARIFA: 4 (13,3%)"]
    end

    subgraph BASE2["FILA DE ACAO N1/N2 — Tabela Ordenada por horas_ate_embarque ASC"]
        T1["Grade Operacional Detalhada: id_chamado | id_pedido | horas_ate_embarque (ASC) | severidade | natureza_bloqueio | etapa_falha | codigo_erro_api | status_whatsapp | time_responsavel | duracao_minutos | sla_atingido"]
    end

    HEADER2 --> MEIO2 --> BASE2
```

#### Especificação dos Visuais da Página 2

| Bloco | Tipo de Visual no Power BI | Configuração / Campos | Regra Operacional de Leitura |
| :--- | :--- | :--- | :--- |
| **Matriz de Calor (Centro-Esquerda)** | Matriz com formatação condicional de fundo em tom único | Linhas: `janela_embarque` (`Imediato 0-6h` até `Planejado >72h`) \| Colunas: `etapa_falha` \| Valores: `[Total Incidentes]` | Revela que **17 dos 30 incidentes (`56,67%`)** ocorrem a menos de 24 horas do voo (`8` em `0-6h` + `9` em `7-24h`), quase todos em `Disparo_WhatsApp` (`9`) e `Retorno_API` (`6`). |
| **Ranking de Erros de API (Centro-Direita)** | Gráfico de Barras Horizontais com *Tooltip* de ação | Eixo Y: `dim_erro_api[codigo_erro_api]` \| Eixo X: `[Total Incidentes]` \| Detalhe no *Tooltip*: `acao_contorno_padrao` e `[MTTR Minutos]` | Passar o mouse sobre `WPP_131026_UNDELIVERABLE` (`6` casos, `133,3 min`) instrui o N1 a acionar fallback por e-mail/SMS no `Atendimento_Humano`, sem escalar indevidamente para Engenharia. |
| **Fila de Ação N1/N2 (Rodapé Largura Total)** | Tabela nativa ordenada por `horas_ate_embarque ASC` | Todas as colunas operacionais + `[MTTR Minutos]` | Formatação de ícone vermelho apenas quando `horas_ate_embarque <= 6` ou `sla_atingido = "Nao"`, colocando `INC-2026-015` (`2h`), `INC-2026-009` (`3h`), `INC-2026-026` (`3h`), `INC-2026-001` (`4h`) e `INC-2026-016` (`4h`) no topo da tela. |

---

## 5. Passo a Passo Rápido para Montar no Power BI Desktop

1. **Importar o CSV com codificação correta:**
   - Abra o **Power BI Desktop** → **Obter Dados** → **Texto/CSV** → selecione `03-dados-e-indicadores/base-incidentes-emissao.csv`.
   - Em *Origem do Arquivo*, selecione **65001: Unicode (UTF-8)**, delimitador **Vírgula** e clique em **Transformar Dados** (Power Query).
2. **Tipar as 11 colunas do Contrato e criar colunas derivadas na Fato:**
   - Confirme os tipos: `data_abertura` e `data_resolucao` como **Data/Hora** (localidade `Inglês (Estados Unidos)` ou formato ISO `yyyy-MM-dd HH:mm:ss`), `horas_ate_embarque` como **Número Inteiro** e as demais como **Texto**.
   - Adicione `fk_data_abertura = Date.From([data_abertura])` (tipo *Data*), `duracao_minutos = Duration.TotalMinutes([data_resolucao] - [data_abertura])` (tipo *Número Inteiro*) e `janela_embarque` com *Coluna Condicional* (`<= 6` → `Imediato (0-6h)`; `<= 24` → `Crítico (7-24h)`; `<= 72` → `Curto Prazo (25-72h)`; senão `Planejado (>72h)`). Renomeie a consulta para `fato_incidentes_emissao`.
3. **Criar as 4 Dimensões do Star Schema:**
   - Crie `dim_severidade_sla`, `dim_erro_api` e `dim_time` via **Inserir Dados** (ou referência com remoção de duplicatas + enriquecimento das colunas de meta `60, 120, 240, 480` min e `ordem_severidade` `1..4`).
   - Crie `dim_calendario` em DAX (`CALENDAR ( DATE(2026, 11, 1), DATE(2026, 11, 30) )`), marque-a como **Tabela de Datas** e adicione a coluna calculada `marco_operacional` destacando `DATE(2026, 11, 18)`.
4. **Conectar os Relacionamentos (`1 : *`):**
   - Na exibição de **Modelo**, conecte `dim_calendario[data]`, `dim_severidade_sla[severidade]`, `dim_erro_api[codigo_erro_api]` e `dim_time[time_responsavel]` às respectivas chaves de `fato_incidentes_emissao`, mantendo filtro de **direção única (`Dimensão → Fato`)**.
5. **Cadastrar a Tabela `_Medidas` e Validar os Totais:**
   - Crie uma tabela vazia `_Medidas`, cole as 8 fórmulas DAX da **Seção 3** e confira num visual de matriz se os números batem 100% com a tabela de auditoria (`Total = 30`, `Limbo = 6`, `Nao_Disparado = 9`, `MTTR = 2,61 h / 156,5 min`, `SLA = 80,00%`, `Falha WPP = 50,00%`, `Crítico <=6h = 8`).
6. **Montar as Páginas 1 e 2 e Configurar Alerta no Serviço:**
   - Monte os visuais conforme os wireframes da **Seção 4** e, ao publicar no **Power BI Service**, crie um alerta no **Data Activator / Power Automate** sobre o cartão `[Pedidos no Limbo Pos-Emissao]` com gatilho `> 0` para notificar imediatamente o canal de `Integracoes_API` e `Sustentacao_N1`.
