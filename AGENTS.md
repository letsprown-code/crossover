# Governança Universal para Agentes de IA (`crossover`)

Este documento orienta **qualquer assistente ou agente de IA** — **Claude, ChatGPT, Google Gemini / Antigravity, GitHub Copilot ou Cursor** — que colabore na construção e manutenção do repositório `crossover` da **Letícia Santana**.

---

## 1. Arquitetura do Monorepo

Cada estudo de caso vive em uma pasta independente na raiz do repositório, com documentação autocontida e contrato próprio de dados:

```text
crossover/
├── README.md                                  # Vitrine geral do portfólio multi-tema
├── AGENTS.md                                  # Governança universal para qualquer IA (este arquivo)
├── CLAUDE.md                                  # Atalho de contexto para sessões no Claude
├── .github/workflows/mapa-areas.yml           # Automação que confere o mapa de áreas em todo PR
├── docs/diagramas/                            # Mapa de áreas do README (JSON + script que gera o SVG)
├── bytebank-documentacao-caixinhas/          # Case: tipos de documentação (Bytebank fictícia)
├── bytebank-documentacao-ddlc/               # Case: documentação do zero com DDLC (Bytebank fictícia)
├── do-pedido-ao-card/                        # Case: do pedido do negócio ao card para agente de código (Viagens Ipê fictícia)
├── ia-post/                                   # Case: sistema para produzir, aprovar e agendar posts (regras, BDD, C4, ADRs)
├── specguard/                                 # Versão pública do SpecGuard (a ferramenta completa fica em repositório privado)
└── sustentacao-jornada-emissao-whatsapp/      # Case: Sustentação de Jornadas Digitais (WhatsApp)
    ├── AGENTS.md                              # Contrato de dados e regras específicas do case
    ├── README.md                              # Visão executiva e mapa dos 4 módulos
    ├── 01-mapeamento-jornada/
    ├── 02-operacao-e-incidentes/
    ├── 03-dados-e-indicadores/
    └── 04-qualidade-e-documentacao/
```

---

## 2. Fluxo de Trabalho com Revisão Humana e DDLC

Todo conteúdo segue o **DDLC** (*Documentation Development Life Cycle*, ciclo de vida de desenvolvimento da documentação) aliado à aprovação humana obrigatória da Letícia:

```mermaid
flowchart LR
  A(["Início: 1. Planejar<br/>(Ler README + AGENTS locais)"]) --> B["2. Estruturar<br/>(Tabelas, diagramas e escopo)"]
  B --> C["3. Escrever<br/>(Ordem direta, sem textão)"]
  C --> D["4. Revisar<br/>(Checar dados, links e LGPD)"]
  D --> E{"5. Aprovação<br/>da Letícia?"}
  E -->|"Ajustar"| C
  E -->|"Aprovado"| F(["Fim: 6. Publicar via<br/>Branch + Pull Request"])
```

---

## 3. Padrão de Escrita, Visual e Acessibilidade

| Dimensão | Regra obrigatória |
| :--- | :--- |
| **Escaneabilidade** | Proibido "textão". Quebre blocos densos em frases curtas, listas numeradas para passos em sequência e tabelas comparativas. |
| **Linguagem simples** | Use ordem direta (`Sujeito + Verbo + Predicado`), voz ativa, termos cotidianos (ex.: *código localizador* em vez de repetir *PNR*; *expiração da chave de acesso (token)* em vez de jargão dramático) e explique todas as siglas na 1ª ocorrência (`RCA`, `SLA`, `MTTR`, `HSM`, `DLQ`, `PNR`, `PAX`). |
| **Formas de fluxograma (ISO 5807)** | Em todo `flowchart LR/TD`, use formas correspondentes estritas: **Início/Fim** em cápsula/oval `(["Início: ..."])` e `(["Fim: ..."])` (nunca retângulo comum); **Decisão** em losango `{"Pergunta?"}`; **Ação/Processo** em retângulo `["Verbo + ação"]`; **Banco de Dados** em cilindro `[("SQL Server")]`; **Fila/Subprocesso automatizado** em borda dupla `[["Fila / Robô"]]`; **Entrada/Saída de mensagem** em paralelogramo `[/"Envia mensagem"/]`. Prefira `flowchart` claro em vez de `sequenceDiagram`. |
| **Mapa de áreas da vitrine** | O diagrama "Como minhas áreas se conectam" do README da raiz é um **mapa de conceitos em SVG**, gerado por `docs/diagramas/gerar_mapa.py` a partir de `docs/diagramas/mapa-areas.json` (fonte única). É a única exceção à regra do Mermaid. Nunca edite à mão o trecho entre os marcadores `mapa-areas`. |
| **Diagramas C4 e Sintaxe Mermaid** | Nos diagramas arquiteturais C4, identifique no título e na legenda **Diagrama C4 Nível 1 (Contexto)** e **Diagrama C4 Nível 2 (Containers)** (`(["👤 Pessoa"])`, `["Sistema"]`, `[["Fila"]]`, `[("Banco")]`). Proteja sempre os rótulos entre aspas duplas (`id["Texto (Detalhe)"]`). |
| **Acessibilidade** | Escreva links autoexplicativos (nunca use "clique aqui"), forneça contexto textual para diagramas e nunca transmita status apenas por cor. |
| **Notas de estudo** | Insira blocos curtos `> 💡 **Nota de estudo:** ...` quando um conceito ajudar a Letícia a revisar rapidamente o porquê técnico da decisão. |

---

## 4. Integridade de Dados, Transparência e LGPD

1. **Fonte única da verdade (*Single Source of Truth — SSOT*):** respeite rigorosamente os nomes de tabelas, colunas, status e códigos de erro definidos no `AGENTS.md` de cada projeto.
2. **Transparência de portfólio e datas simuladas:** mantenha explícito em títulos e aberturas que bases CSV, pedidos, incidentes e datas (ex.: `Nov/2026`, `18/11/2026`, `23/11/2026`) são **cenários e datas simulados para fins educacionais e de portfólio**.
3. **Zero invenção e zero nomes internos em docs públicos:** nunca crie números divergentes dos arquivos de dados do projeto (marque hipóteses pendentes com **`[validar]`**) e nunca mencione nomes internos de agentes nos documentos públicos de conteúdo (restritos apenas ao `AGENTS.md`).
4. **Privacidade (LGPD — Lei Geral de Proteção de Dados, Lei 13.709/2018):** é proibido registrar credenciais, chaves de API, chaves de acesso (tokens) reais, CPFs, telefones reais ou dados financeiros no repositório. Nos exemplos técnicos, utilize sempre dados mascarados.

---

## 5. Portfólio Sempre em Dia

Toda alteração no `crossover` (projeto novo, renomeado, concluído ou removido) só está pronta quando a vitrine também está:

1. Atualize `docs/diagramas/mapa-areas.json` e rode `python3 docs/diagramas/gerar_mapa.py`.
2. Rode `python3 docs/diagramas/gerar_mapa.py --checar`. O resultado precisa ser "Mapa de áreas em dia".
3. Confira a tabela de projetos do README da raiz e a árvore de pastas deste arquivo.
4. Busque o nome do projeto no repositório e corrija textos, imagens e links que ficaram desatualizados em outras pastas.
5. Liste no pedido de aprovação o que foi conferido e o que mudou.

---

## 6. Governança de Git e Aprendizado Contínuo

- **Sem commit ou push automático:** agentes preparam e validam os arquivos em rascunho local. Comandos `git commit`, `git push` e abertura/merge de PR só ocorrem após autorização expressa da Letícia, sempre em branch dedicada.
- **Memória compartilhada entre IAs:** este repositório conversa com o ecossistema da conta `letsprown-code` — especialmente o **Time do Jobs** (`orquestradores/jobs`), o PO Learning Journal (privado) e o [QA Learning Journal](https://github.com/letsprown-code/qa-learning-journal) — para que boas práticas de Produto, QA, Dados e Technical Writing evoluam juntas em qualquer ferramenta de IA.
