/* =============================================================================
   PROJETO: Sustentação de Jornadas Digitais (WhatsApp — Pós-Compra Aéreo)
   ARQUIVO: 03-dados-e-indicadores/queries-sql-server.sql
   BANCO ALVO: Microsoft SQL Server 2019+ / Azure SQL Database (T-SQL)
   FONTE DE DADOS: 03-dados-e-indicadores/base-incidentes-emissao.csv (30 linhas)
   ESPECIALISTA: Edgar Codd (codd-dados-sql) — Modelagem Relacional & Observabilidade
   =============================================================================
   OBJETIVO DESTE SCRIPT:
   Fornecer o contrato físico da tabela fato, a rotina de carga do CSV e as
   5 consultas operacionais/executivas para diagnóstico de pedidos no limbo,
   cálculo preciso de MTTR, ranking de falhas de integração e auditoria de SLA.
   ============================================================================= */

SET NOCOUNT ON;
GO

/* =============================================================================
   SEÇÃO 0 — DDL DO CONTRATO DE DADOS, ÍNDICES OPERACIONAIS E CARGA (BULK INSERT)
   =============================================================================
   [NOTA DE ESTUDO — INTEGRIDADE DECLARATIVA NO BANCO]:
   Em vez de confiar apenas na aplicação para validar domínios ("P1".."P4",
   status do WhatsApp ou janelas positivas), declaramos CHECK CONSTRAINTS
   diretamente na tabela. Segundo o modelo relacional de Codd, a integridade de
   domínio pertence ao esquema de dados, impedindo que cargas manuais ou bugs
   de integração sujem os indicadores do Power BI.
   ============================================================================= */

IF OBJECT_ID('dbo.fato_incidentes_emissao', 'U') IS NOT NULL
    DROP TABLE dbo.fato_incidentes_emissao;
GO

CREATE TABLE dbo.fato_incidentes_emissao (
    id_chamado          VARCHAR(20)  NOT NULL,
    id_pedido           VARCHAR(20)  NOT NULL,
    data_abertura       DATETIME     NOT NULL,
    data_resolucao      DATETIME     NOT NULL,
    horas_ate_embarque  INT          NOT NULL,
    severidade          VARCHAR(2)   NOT NULL,
    etapa_falha         VARCHAR(30)  NOT NULL,
    codigo_erro_api     VARCHAR(40)  NOT NULL,
    status_whatsapp     VARCHAR(20)  NOT NULL,
    time_responsavel    VARCHAR(30)  NOT NULL,
    sla_atingido        VARCHAR(3)   NOT NULL,

    -- Chave Primária Clusterizada pelo identificador único do incidente
    CONSTRAINT PK_fato_incidentes_emissao
        PRIMARY KEY CLUSTERED (id_chamado ASC),

    -- Regras de formato e coerência temporal
    CONSTRAINT CK_fato_id_pedido_formato
        CHECK (id_pedido LIKE 'PED-[0-9][0-9][0-9][0-9][0-9]%'),
    CONSTRAINT CK_fato_datas_coerentes
        CHECK (data_resolucao >= data_abertura),
    CONSTRAINT CK_fato_horas_embarque_positivas
        CHECK (horas_ate_embarque >= 0),

    -- Domínios estritos exigidos pela Especificação Mestre (Seção 5)
    CONSTRAINT CK_fato_severidade_dominio
        CHECK (severidade IN ('P1', 'P2', 'P3', 'P4')),
    CONSTRAINT CK_fato_etapa_falha_dominio
        CHECK (etapa_falha IN ('Pagamento', 'Fila_Emissao', 'Retorno_API', 'Disparo_WhatsApp')),
    CONSTRAINT CK_fato_codigo_erro_dominio
        CHECK (codigo_erro_api IN (
            'HTTP_504_TIMEOUT',
            'ERR_CIA_AEREA_TARIFA',
            'WPP_131026_UNDELIVERABLE',
            'WEBHOOK_401_UNAUTHORIZED',
            'NONE'
        )),
    CONSTRAINT CK_fato_status_whatsapp_dominio
        CHECK (status_whatsapp IN ('Sent', 'Delivered', 'Read', 'Failed', 'Nao_Disparado')),
    CONSTRAINT CK_fato_time_responsavel_dominio
        CHECK (time_responsavel IN (
            'Sustentacao_N1',
            'Integracoes_API',
            'Motor_Emissao',
            'Atendimento_Humano'
        )),
    CONSTRAINT CK_fato_sla_atingido_dominio
        CHECK (sla_atingido IN ('Sim', 'Nao'))
);
GO

/* -----------------------------------------------------------------------------
   ÍNDICES NÃO-CLUSTERIZADOS RECOMENDADOS PARA OPERAÇÃO E PAINEL
   [NOTA DE ESTUDO — FILTERED INDEX NO SQL SERVER]:
   O índice IX_fato_incidentes_limbo_whatsapp usa a cláusula WHERE para indexar
   APENAS os registros com status_whatsapp = 'Nao_Disparado'. Em produção, onde
   99% das mensagens são 'Delivered' ou 'Read', um índice filtrado ocupa uma
   fração mínima de memória (Buffer Pool) e responde instantaneamente à fila N1.
   ----------------------------------------------------------------------------- */

CREATE NONCLUSTERED INDEX IX_fato_incidentes_limbo_whatsapp
    ON dbo.fato_incidentes_emissao (horas_ate_embarque ASC, data_abertura ASC)
    INCLUDE (id_pedido, severidade, etapa_falha, codigo_erro_api, time_responsavel, data_resolucao, sla_atingido)
    WHERE status_whatsapp = 'Nao_Disparado';

CREATE NONCLUSTERED INDEX IX_fato_incidentes_severidade_sla
    ON dbo.fato_incidentes_emissao (severidade ASC, sla_atingido ASC)
    INCLUDE (data_abertura, data_resolucao, horas_ate_embarque);

CREATE NONCLUSTERED INDEX IX_fato_incidentes_abertura_analitico
    ON dbo.fato_incidentes_emissao (data_abertura ASC)
    INCLUDE (etapa_falha, codigo_erro_api, status_whatsapp, time_responsavel, sla_atingido);
GO

/* -----------------------------------------------------------------------------
   CARGA DO ARQUIVO CSV (BULK INSERT)
   [NOTA DE ESTUDO — POR QUE USAR CHECK_CONSTRAINTS NO BULK INSERT?]:
   Por padrão, o SQL Server ignora restrições CHECK durante o BULK INSERT para
   ganhar velocidade, marcando a constraint como "not trusted" no catálogo.
   Passar CHECK_CONSTRAINTS força a validação linha a linha na entrada e mantém
   o otimizador de consultas confiando nas restrições da tabela.
   Ajuste o caminho físico abaixo para o diretório onde o CSV está hospedado
   no servidor SQL Server antes de executar a carga.
   ----------------------------------------------------------------------------- */

SET DATEFORMAT ymd;

/*
BULK INSERT dbo.fato_incidentes_emissao
FROM '/var/opt/mssql/data/base-incidentes-emissao.csv' -- Caminho Linux/Container ou 'C:\Dados\base-incidentes-emissao.csv'
WITH (
    FIRSTROW          = 2,          -- Pula o cabeçalho da linha 1
    FIELDTERMINATOR   = ',',        -- Separador de colunas padrão CSV
    ROWTERMINATOR     = '0x0d0a',   -- Quebra CRLF (use '0x0a' se o arquivo estiver em LF puro)
    CODEPAGE          = '65001',    -- UTF-8
    TABLOCK,                        -- Minimiza logging durante a carga em lote
    CHECK_CONSTRAINTS               -- Valida todas as CHECK constraints na importação
);
*/
GO


/* =============================================================================
   CONSULTA 1 — IDENTIFICAÇÃO DE PEDIDOS NO LIMBO (status_whatsapp = 'Nao_Disparado')
   =============================================================================
   CONTEXTO OPERACIONAL:
   Nem todo pedido com status_whatsapp = 'Nao_Disparado' está no mesmo estágio:
   - Quando etapa_falha = 'Disparo_WhatsApp', a passagem JÁ FOI EMITIDA na cia
     aérea e gravada no banco, mas o cliente ficou no escuro (Limbo Pós-Emissão).
   - Quando etapa_falha = 'Retorno_API', o motor nem sequer recebeu o bilhete
     por timeout da cia aérea (Retido Pré-Emissão).

   [NOTA DE ESTUDO — ORDENAÇÃO POR RISCO REAL]:
   Ordenamos por horas_ate_embarque ASC (e não por ordem de abertura!) porque
   um passageiro embarcando em 4 horas tem risco imediato de perda de voo
   (no-show involuntário), devendo furar a fila do reprocessamento manual.
   ============================================================================= */

-- 1A. Visão Completa: Todos os pedidos sem disparo no WhatsApp (9 registros)
SELECT
    f.id_chamado,
    f.id_pedido,
    f.horas_ate_embarque,
    f.severidade,
    CASE
        WHEN f.etapa_falha = 'Disparo_WhatsApp' THEN 'Limbo_Pos_Emissao (Bilhete Emitido)'
        ELSE 'Retido_Pre_Emissao (Sem Localizador)'
    END AS natureza_bloqueio,
    f.etapa_falha,
    f.codigo_erro_api,
    f.time_responsavel,
    f.data_abertura,
    f.data_resolucao,
    DATEDIFF(MINUTE, f.data_abertura, f.data_resolucao) AS tempo_resolucao_min,
    f.sla_atingido
FROM dbo.fato_incidentes_emissao AS f
WHERE f.status_whatsapp = 'Nao_Disparado'
ORDER BY
    f.horas_ate_embarque ASC,
    f.data_abertura ASC;

/* -----------------------------------------------------------------------------
   RESULTADO ESPERADO NA BASE DE 30 LINHAS (CONSULTA 1A — 9 REGISTROS):
   - Total = 9 pedidos ('Nao_Disparado'), sendo 6 no Limbo Pós-Emissão e 3 Retidos Pré-Emissão:
     1) INC-2026-001 | PED-98412 | 4h  | P1 | Retorno_API      | HTTP_504_TIMEOUT         | 40 min  | Sim
     2) INC-2026-016 | PED-98515 | 4h  | P1 | Disparo_WhatsApp | WEBHOOK_401_UNAUTHORIZED | 84 min  | Nao
     3) INC-2026-005 | PED-98440 | 5h  | P1 | Retorno_API      | HTTP_504_TIMEOUT         | 75 min  | Nao
     4) INC-2026-017 | PED-98518 | 5h  | P1 | Disparo_WhatsApp | WEBHOOK_401_UNAUTHORIZED | 84 min  | Nao
     5) INC-2026-018 | PED-98521 | 11h | P2 | Disparo_WhatsApp | WEBHOOK_401_UNAUTHORIZED | 105 min | Sim
     6) INC-2026-010 | PED-98474 | 12h | P2 | Retorno_API      | HTTP_504_TIMEOUT         | 160 min | Nao
     7) INC-2026-019 | PED-98524 | 16h | P2 | Disparo_WhatsApp | WEBHOOK_401_UNAUTHORIZED | 108 min | Sim
     8) INC-2026-020 | PED-98529 | 38h | P3 | Disparo_WhatsApp | WEBHOOK_401_UNAUTHORIZED | 110 min | Sim
     9) INC-2026-021 | PED-98533 | 84h | P4 | Disparo_WhatsApp | WEBHOOK_401_UNAUTHORIZED | 102 min | Sim
   ----------------------------------------------------------------------------- */

-- 1B. Filtro Cirúrgico: Apenas Limbo Pós-Emissão (Bilhete emitido, webhook falhou — 6 registros)
SELECT
    f.id_chamado,
    f.id_pedido,
    f.horas_ate_embarque,
    f.severidade,
    f.codigo_erro_api,
    f.time_responsavel,
    f.data_abertura,
    f.data_resolucao,
    DATEDIFF(MINUTE, f.data_abertura, f.data_resolucao) AS tempo_resolucao_min,
    f.sla_atingido
FROM dbo.fato_incidentes_emissao AS f
WHERE f.etapa_falha     = 'Disparo_WhatsApp'
  AND f.status_whatsapp = 'Nao_Disparado'
ORDER BY
    f.horas_ate_embarque ASC,
    f.data_abertura ASC;

/* -----------------------------------------------------------------------------
   RESULTADO ESPERADO NA BASE DE 30 LINHAS (CONSULTA 1B — 6 REGISTROS):
   Isola exatamente o surto de 18/11/2026 (08:12 às 09:02) por expiração de token
   (WEBHOOK_401_UNAUTHORIZED): INC-2026-016 (4h, P1, Nao), INC-2026-017 (5h, P1, Nao),
   INC-2026-018 (11h, P2, Sim), INC-2026-019 (16h, P2, Sim), INC-2026-020 (38h, P3, Sim)
   e INC-2026-021 (84h, P4, Sim).
   ----------------------------------------------------------------------------- */
GO


/* =============================================================================
   CONSULTA 2 — CÁLCULO DE MTTR (MEAN TIME TO RESOLUTION) POR SEVERIDADE E GERAL
   =============================================================================
   [NOTA DE ESTUDO — POR QUE NÃO USAR DATEDIFF(HOUR, ...)?]:
   No SQL Server, DATEDIFF(HOUR, inicio, fim) conta apenas quantas "viradas de
   hora cheia" existiram entre dois horários (ex.: das 08:55 às 09:05 retorna 1
   hora, embora tenham passado só 10 minutos; das 08:12 às 09:36 retorna 1 hora,
   escondendo 24 minutos!).
   Além disso, dividir inteiros em T-SQL (ex.: 84 / 60) trunca as casas decimais
   e devolve 1 em vez de 1.40.
   A prática correta é:
     1) Medir na menor granularidade útil: DATEDIFF(MINUTE, data_abertura, data_resolucao)
     2) Dividir por literal decimal (60.0) ANTES ou DEPOIS da média para forçar
        conversão implícita para NUMERIC e preservar precisão decimal.
   ============================================================================= */

WITH base_tempos AS (
    SELECT
        f.severidade,
        DATEDIFF(MINUTE, f.data_abertura, f.data_resolucao) AS minutos_resolucao,
        CASE f.severidade
            WHEN 'P1' THEN 60
            WHEN 'P2' THEN 120
            WHEN 'P3' THEN 240
            WHEN 'P4' THEN 480
        END AS meta_sla_minutos
    FROM dbo.fato_incidentes_emissao AS f
)
SELECT
    ISNULL(b.severidade, 'TOTAL_GERAL') AS severidade,
    COUNT(*)                            AS qtd_chamados,
    MAX(CASE WHEN GROUPING(b.severidade) = 0 THEN b.meta_sla_minutos END) AS meta_sla_min,
    CAST(
        MAX(CASE WHEN GROUPING(b.severidade) = 0 THEN b.meta_sla_minutos / 60.0 END)
        AS DECIMAL(10, 2)
    )                                   AS meta_sla_horas,
    CAST(AVG(b.minutos_resolucao * 1.0) AS DECIMAL(10, 1))        AS mttr_minutos,
    CAST(AVG(b.minutos_resolucao / 60.0) AS DECIMAL(10, 2))       AS mttr_horas,
    MIN(b.minutos_resolucao)            AS menor_tempo_min,
    MAX(b.minutos_resolucao)            AS maior_tempo_min
FROM base_tempos AS b
GROUP BY GROUPING SETS (
    (b.severidade),
    ()
)
ORDER BY
    GROUPING(b.severidade) ASC,
    b.severidade ASC;

/* -----------------------------------------------------------------------------
   RESULTADO ESPERADO NA BASE DE 30 LINHAS (CONSULTA 2):
   severidade  | qtd | meta_min | meta_h | mttr_min | mttr_horas | min | max
   ------------+-----+----------+--------+----------+------------+-----+-----
   P1          |  8  |    60    |  1.00  |   56.9   |    0.95    |  40 |  84
   P2          |  9  |   120    |  2.00  |  104.2   |    1.74    |  90 | 160
   P3          |  7  |   240    |  4.00  |  185.0   |    3.08    | 110 | 290
   P4          |  6  |   480    |  8.00  |  334.5   | 5.58 (5.57)| 102 | 540
   TOTAL_GERAL | 30  |   NULL   |  NULL  |  156.5   |    2.61    |  40 | 540

   *Nota de precisão em P4: 334,5 min / 60 = 5,575 h exatos. Em DECIMAL(10,2)
   do T-SQL (arredondamento comercial half-up), 5.575 exibe 5.58; em ponto
   flutuante IEEE-754 (FLOAT / Power BI DAX), 334.5 / 60 exibe 5,57 h.
   ----------------------------------------------------------------------------- */
GO


/* =============================================================================
   CONSULTA 3 — RANKING DE ERROS DE API (codigo_erro_api)
   =============================================================================
   [NOTA DE ESTUDO — DUPLA BASE PERCENTUAL COM NULLIF E 100.0]:
   - Multiplicar por 100.0 evita divisão inteira (onde 7 / 30 resultaria em 0).
   - Envolver o denominador em NULLIF(denominador, 0) evita o erro fatal
     "Divide by zero error encountered (Msg 8134)" caso um filtro de data retorne
     0 linhas: a divisão por NULL retorna NULL com segurança em vez de quebrar!
   - Calculamos 2 percentuais complementares:
       a) pct_sobre_total_chamados (base = 30 incidentes totais)
       b) pct_sobre_falhas_api     (base = 23 incidentes onde codigo_erro_api <> 'NONE')
   ============================================================================= */

WITH contagem_erros AS (
    SELECT
        f.codigo_erro_api,
        COUNT(*) AS qtd_ocorrencias,
        AVG(DATEDIFF(MINUTE, f.data_abertura, f.data_resolucao) * 1.0) AS mttr_min,
        SUM(CASE WHEN f.sla_atingido = 'Nao' THEN 1 ELSE 0 END) AS qtd_estouros_sla
    FROM dbo.fato_incidentes_emissao AS f
    GROUP BY f.codigo_erro_api
),
etapa_predominante AS (
    SELECT
        f.codigo_erro_api,
        f.etapa_falha,
        f.time_responsavel,
        COUNT(*) AS qtd_na_etapa,
        ROW_NUMBER() OVER (
            PARTITION BY f.codigo_erro_api
            ORDER BY COUNT(*) DESC, f.etapa_falha ASC
        ) AS rn
    FROM dbo.fato_incidentes_emissao AS f
    GROUP BY
        f.codigo_erro_api,
        f.etapa_falha,
        f.time_responsavel
)
SELECT
    DENSE_RANK() OVER (ORDER BY c.qtd_ocorrencias DESC) AS posicao_ranking,
    c.codigo_erro_api,
    c.qtd_ocorrencias,
    CAST(
        c.qtd_ocorrencias * 100.0
        / NULLIF(SUM(c.qtd_ocorrencias) OVER (), 0)
        AS DECIMAL(5, 2)
    ) AS pct_sobre_total_chamados,
    CASE
        WHEN c.codigo_erro_api = 'NONE' THEN NULL
        ELSE CAST(
            c.qtd_ocorrencias * 100.0
            / NULLIF(
                SUM(CASE WHEN c.codigo_erro_api <> 'NONE' THEN c.qtd_ocorrencias ELSE 0 END) OVER (),
                0
            )
            AS DECIMAL(5, 2)
        )
    END AS pct_sobre_falhas_integracao,
    ep.etapa_falha      AS etapa_predominante,
    ep.time_responsavel AS time_acionado,
    CAST(c.mttr_min AS DECIMAL(10, 1)) AS mttr_minutos,
    c.qtd_estouros_sla
FROM contagem_erros AS c
INNER JOIN etapa_predominante AS ep
    ON ep.codigo_erro_api = c.codigo_erro_api
   AND ep.rn = 1
ORDER BY
    c.qtd_ocorrencias DESC,
    CASE WHEN c.codigo_erro_api = 'NONE' THEN 1 ELSE 0 END ASC,
    c.codigo_erro_api ASC;

/* -----------------------------------------------------------------------------
   RESULTADO ESPERADO NA BASE DE 30 LINHAS (CONSULTA 3):
   rk | codigo_erro_api          | qtd | %_total | %_integracao | etapa_predom.    | time_acionado      | mttr_min | sla_nao
   ---+--------------------------+-----+---------+--------------+------------------+--------------------+----------+--------
   1  | WEBHOOK_401_UNAUTHORIZED |  7  |  23.33  |    30.43     | Disparo_WhatsApp | Integracoes_API    |   90.7   |   2
   1  | NONE                     |  7  |  23.33  |     NULL     | Fila_Emissao*    | Sustentacao_N1     |  282.9   |   1
   2  | HTTP_504_TIMEOUT         |  6  |  20.00  |    26.09     | Retorno_API*     | Motor_Emissao      |  118.3   |   3
   2  | WPP_131026_UNDELIVERABLE |  6  |  20.00  |    26.09     | Disparo_WhatsApp | Atendimento_Humano |  133.3   |   0
   3  | ERR_CIA_AEREA_TARIFA     |  4  |  13.33  |    17.39     | Retorno_API      | Motor_Emissao      |  142.5   |   0
   (*NONE ocorre 4x em Fila_Emissao e 3x em Pagamento; HTTP_504_TIMEOUT ocorre 4x em Retorno_API e 2x em Fila_Emissao)
   ----------------------------------------------------------------------------- */
GO


/* =============================================================================
   CONSULTA 4 — TAXA DE COMPLIANCE DE SLA (GERAL E POR SEVERIDADE) + AUDITORIA
   =============================================================================
   [NOTA DE ESTUDO — AGREGAÇÃO CONDICIONAL + GROUPING SETS]:
   Em vez de rodar duas queries separadas (uma por severidade e outra sem GROUP BY
   unidas com UNION ALL, lendo a tabela duas vezes), usamos GROUPING SETS para
   calcular as quebras por severidade e o consolidado geral numa única varredura.
   ============================================================================= */

-- 4A. Painel Consolidado de Compliance de SLA (Por Severidade + Geral)
SELECT
    ISNULL(f.severidade, 'TOTAL_GERAL') AS severidade,
    COUNT(*)                            AS total_incidentes,
    SUM(CASE WHEN f.sla_atingido = 'Sim' THEN 1 ELSE 0 END) AS resolvidos_no_prazo,
    SUM(CASE WHEN f.sla_atingido = 'Nao' THEN 1 ELSE 0 END) AS sla_estourado,
    CAST(
        SUM(CASE WHEN f.sla_atingido = 'Sim' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(*), 0)
        AS DECIMAL(5, 2)
    ) AS taxa_compliance_sla_pct
FROM dbo.fato_incidentes_emissao AS f
GROUP BY GROUPING SETS (
    (f.severidade),
    ()
)
ORDER BY
    GROUPING(f.severidade) ASC,
    f.severidade ASC;

/* -----------------------------------------------------------------------------
   RESULTADO ESPERADO NA BASE DE 30 LINHAS (CONSULTA 4A):
   severidade  | total_incidentes | resolvidos_no_prazo | sla_estourado | taxa_compliance_sla_pct
   ------------+------------------+---------------------+---------------+------------------------
   P1          |        8         |          5          |       3       |          62.50
   P2          |        9         |          8          |       1       |          88.89
   P3          |        7         |          6          |       1       |          85.71
   P4          |        6         |          5          |       1       |          83.33
   TOTAL_GERAL |       30         |         24          |       6       |          80.00
   ----------------------------------------------------------------------------- */

-- 4B. Auditoria Detalhada dos 6 Chamados com Estouro de SLA (Quanto passou da meta?)
SELECT
    f.id_chamado,
    f.id_pedido,
    f.severidade,
    f.horas_ate_embarque,
    f.etapa_falha,
    f.codigo_erro_api,
    f.time_responsavel,
    DATEDIFF(MINUTE, f.data_abertura, f.data_resolucao) AS tempo_real_min,
    CASE f.severidade
        WHEN 'P1' THEN 60
        WHEN 'P2' THEN 120
        WHEN 'P3' THEN 240
        WHEN 'P4' THEN 480
    END AS meta_sla_min,
    DATEDIFF(MINUTE, f.data_abertura, f.data_resolucao) -
    CASE f.severidade
        WHEN 'P1' THEN 60
        WHEN 'P2' THEN 120
        WHEN 'P3' THEN 240
        WHEN 'P4' THEN 480
    END AS minutos_acima_do_sla
FROM dbo.fato_incidentes_emissao AS f
WHERE f.sla_atingido = 'Nao'
ORDER BY
    f.severidade ASC,
    f.data_abertura ASC;

/* -----------------------------------------------------------------------------
   RESULTADO ESPERADO NA BASE DE 30 LINHAS (CONSULTA 4B — 6 ESTOUROS):
   - INC-2026-005 (P1, 5h,   Retorno_API,      HTTP_504_TIMEOUT)         ->  75 min (meta  60, +15 min)
   - INC-2026-016 (P1, 4h,   Disparo_WhatsApp, WEBHOOK_401_UNAUTHORIZED) ->  84 min (meta  60, +24 min)
   - INC-2026-017 (P1, 5h,   Disparo_WhatsApp, WEBHOOK_401_UNAUTHORIZED) ->  84 min (meta  60, +24 min)
   - INC-2026-010 (P2, 12h,  Retorno_API,      HTTP_504_TIMEOUT)         -> 160 min (meta 120, +40 min)
   - INC-2026-013 (P3, 52h,  Fila_Emissao,     HTTP_504_TIMEOUT)         -> 290 min (meta 240, +50 min)
   - INC-2026-025 (P4, 168h, Pagamento,        NONE)                     -> 540 min (meta 480, +60 min)
   ----------------------------------------------------------------------------- */
GO


/* =============================================================================
   CONSULTA 5 (BÔNUS OPERACIONAL) — MATRIZ DE RISCO: JANELA DE EMBARQUE × ETAPA
   =============================================================================
   CONTEXTO PARA O PAINEL OPERACIONAL (POWER BI — PÁGINA 2):
   Cruza a urgência real do passageiro (faixas de horas_ate_embarque) com a
   camada técnica em que a jornada quebrou (etapa_falha), permitindo enxergar
   onde estão concentrados os passageiros prestes a embarcar.
   ============================================================================= */

WITH classificacao_janela AS (
    SELECT
        CASE
            WHEN f.horas_ate_embarque <= 6              THEN 1
            WHEN f.horas_ate_embarque BETWEEN 7 AND 24  THEN 2
            WHEN f.horas_ate_embarque BETWEEN 25 AND 72 THEN 3
            ELSE 4
        END AS ordem_janela,
        CASE
            WHEN f.horas_ate_embarque <= 6              THEN 'Imediato (0-6h)'
            WHEN f.horas_ate_embarque BETWEEN 7 AND 24  THEN 'Critico (7-24h)'
            WHEN f.horas_ate_embarque BETWEEN 25 AND 72 THEN 'Curto Prazo (25-72h)'
            ELSE 'Planejado (>72h)'
        END AS janela_embarque,
        f.etapa_falha,
        f.sla_atingido
    FROM dbo.fato_incidentes_emissao AS f
)
SELECT
    j.janela_embarque,
    SUM(CASE WHEN j.etapa_falha = 'Pagamento'        THEN 1 ELSE 0 END) AS qtd_pagamento,
    SUM(CASE WHEN j.etapa_falha = 'Fila_Emissao'     THEN 1 ELSE 0 END) AS qtd_fila_emissao,
    SUM(CASE WHEN j.etapa_falha = 'Retorno_API'      THEN 1 ELSE 0 END) AS qtd_retorno_api,
    SUM(CASE WHEN j.etapa_falha = 'Disparo_WhatsApp' THEN 1 ELSE 0 END) AS qtd_disparo_whatsapp,
    COUNT(*)                                                            AS total_na_janela,
    SUM(CASE WHEN j.sla_atingido = 'Nao'             THEN 1 ELSE 0 END) AS qtd_sla_estourado,
    CAST(
        SUM(CASE WHEN j.sla_atingido = 'Sim' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(*), 0)
        AS DECIMAL(5, 2)
    ) AS compliance_sla_pct
FROM classificacao_janela AS j
GROUP BY
    j.ordem_janela,
    j.janela_embarque
ORDER BY
    j.ordem_janela ASC;

/* -----------------------------------------------------------------------------
   RESULTADO ESPERADO NA BASE DE 30 LINHAS (CONSULTA 5):
   janela_embarque      | pagamento | fila_emissao | retorno_api | disparo_wpp | total | sla_nao | sla_%
   ---------------------+-----------+--------------+-------------+-------------+-------+---------+-------
   Imediato (0-6h)      |     0     |       1      |      3      |      4      |   8   |    3    | 62.50
   Critico (7-24h)      |     0     |       1      |      3      |      5      |   9   |    1    | 88.89
   Curto Prazo (25-72h) |     1     |       2      |      2      |      2      |   7   |    1    | 85.71
   Planejado (>72h)     |     2     |       2      |      0      |      2      |   6   |    1    | 83.33
   ----------------------------------------------------------------------------- */
GO
