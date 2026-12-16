# Instruções para o Claude (`crossover`)

Este repositório reúne estudos de caso de portfólio da **Letícia Santana** em formato **monorepo** (uma pasta por projeto). Antes de criar ou editar qualquer arquivo, siga este roteiro.

---

## 1. Onde ler antes de agir

1. Leia o [README da raiz (`README.md`)](README.md) para localizar os projetos ativos.
2. Leia o [guia universal de agentes (`AGENTS.md`)](AGENTS.md) da raiz.
3. Entre na pasta do projeto alvo e leia o `AGENTS.md` e o `README.md` locais por completo antes de propor mudanças.

---

## 2. Estilo obrigatório (zero "textão")

| Regra | Como aplicar |
| :--- | :--- |
| **Ordem direta** | Escreva frases curtas (`Sujeito + Verbo + Complemento`). Prefira a segunda pessoa ("você") em passos operacionais e explique todas as siglas na 1ª ocorrência (`RCA`, `SLA`, `MTTR`, `HSM`, `DLQ`, `PNR`, `PAX`). |
| **Visual primeiro** | Use tabelas com cabeçalho e fluxogramas **Mermaid** (`flowchart LR` ou `flowchart TD`) no lugar de parágrafos longos ou diagramas de sequência densos. **Exceção:** o mapa de áreas do README da raiz é um SVG gerado por script (veja a seção 4). |
| **Formas de fluxograma (ISO 5807)** | **Início e Fim:** cápsula/oval `(["Início: ..."])` e `(["Fim: ..."])` (nunca retângulo comum) · **Decisão:** losango `{"Pergunta?"}` · **Ação/Processo:** retângulo `["Verbo + ação"]` · **Banco de Dados:** cilindro `[("SQL Server")]` · **Fila/Subprocesso:** borda dupla `[["Fila / Robô"]]` · **Entrada/Saída de mensagem:** paralelogramo `[/"Envia mensagem no WhatsApp"/]`. |
| **Diagramas C4** | Identifique explicitamente no título e legenda como **Diagrama C4 Nível 1 (Contexto)** ou **Diagrama C4 Nível 2 (Containers)**, usando `(["👤 Pessoa"])` para atores, `["Sistema"]` para aplicações, `[["Fila"]]` para filas e `[("Banco")]` para bancos de dados. |
| **Sintaxe Mermaid segura** | Coloque todos os rótulos entre aspas duplas sempre que houver parênteses, dois-pontos, barras ou `<br/>`: `A["Disparo WhatsApp<br/>(HTTP 401)"]`. |
| **Caderno de consulta** | Inclua notas curtas `> 💡 **Nota de estudo:** ...` conectando a prática aos fundamentos de Produto, QA, Dados e Technical Writing. |
| **Acessibilidade** | Nunca use "clique aqui". O texto do link deve descrever exatamente o destino. Não dependa apenas de cor para transmitir status. |
| **Ciclo DDLC** | Planeje público e objetivo antes de escrever (*Documentation Development Life Cycle*), mantenha terminologia única (*Single Source of Truth — SSOT*) e revise dados cruzados antes de entregar. |

---

## 3. Transparência, Privacidade e Fonte Real

- **Dados e datas simulados às claras:** todo estudo de caso deve deixar explícito que os dados e as datas (ex.: `Nov/2026 — período simulado`, `18/11/2026 — data simulada`) são fictícios para demonstração técnica.
- **Fonte real, nada inventado:** não invente métricas fora da base oficial de cada projeto. Marque qualquer suposição com **`[validar]`**.
- **Proteção de dados (LGPD — Lei Geral de Proteção de Dados):** nunca grave senhas, chaves de acesso (tokens) reais, chaves de API, CPF, CNPJ, telefone real ou dados bancários, nem exponha nomes internos de agentes nos documentos públicos de conteúdo.

---

## 4. Portfólio sempre em dia (vale para toda atualização)

O README da raiz é a vitrine do portfólio. Toda mudança no `crossover` passa por este checklist **antes** de pedir o "aprovado":

| # | O que conferir | Como |
| :--- | :--- | :--- |
| 1 | O projeto novo, renomeado ou concluído está no mapa de áreas | Edite [`docs/diagramas/mapa-areas.json`](docs/diagramas/mapa-areas.json) e rode `python3 docs/diagramas/gerar_mapa.py` |
| 2 | O mapa, o SVG e o README batem entre si | Rode `python3 docs/diagramas/gerar_mapa.py --checar` (precisa dizer "Mapa de áreas em dia") |
| 3 | A tabela "Projetos neste repositório" do README tem o projeto, com a situação certa (✅ ou 🚧) | Leitura do README |
| 4 | A árvore de pastas do `AGENTS.md` mostra a pasta do projeto | Leitura do `AGENTS.md` |
| 5 | Textos, imagens e links que citam o projeto em outras pastas continuam certos | Busque o nome do projeto no repositório (`grep -rn "nome"`) |

Não edite à mão o trecho entre `<!-- mapa-areas:inicio -->` e `<!-- mapa-areas:fim -->` no README: ele é gerado pelo script.

O item 2 também roda sozinho no GitHub: a automação [`Mapa de áreas em dia`](.github/workflows/mapa-areas.yml) confere todo Pull Request e todo envio para a `main`. Se ela falhar, o Pull Request mostra o erro e o que rodar para corrigir.

---

## 5. Fluxo Git e Aprovação da Letícia

- **Aprovação obrigatória:** nenhuma alteração é commitada ou enviada ao GitHub (`git commit`, `git push`, criação de PR) sem o **"aprovado"** explícito da Letícia.
- **Trabalho em branch:** quando autorizado a versionar, crie branch descritiva (`feat/<projeto>-<escopo>` ou `docs/<projeto>-<ajuste>`) e abra Pull Request para revisão.

---

## 6. Aprendizado Contínuo e Governança de IA

Os padrões aplicados aqui conversam com o ecossistema da Letícia no GitHub:

- **Orquestração interna:** diretrizes compartilhadas com `letsprown-code/orquestradores/jobs` (detalhadas apenas em `AGENTS.md`).
- **Diários de estudo:** `po-learning-journal` (Produto + Technical Writing/DDLC, **privado**: não linkar nos documentos públicos) e `qa-learning-journal` (QA e Segurança de Dados). Os projetos práticos desses cursos vivem aqui no `crossover`.
