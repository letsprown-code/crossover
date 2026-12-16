# Revisão dos cards com o SpecGuard

> 📌 **Transparência:** cenário, empresa e dados simulados.

Cada card passou pelo **SpecGuard**, a skill de revisão de requisitos criada pela Letícia. Ele compara o card com as [regras de negócio](../02-regras/regras-de-negocio.md), dá nota em 6 dimensões, conta a prontidão (10 itens) e só diz "pronta" com nota ≥ 75, nenhum problema crítico e prontidão ≥ 80%. As contas e a busca por invenção foram conferidas pelos scripts do próprio SpecGuard (`nota.py` e `checa_invencao.py`).

## Rodada 1 · cards v1 (16/12/2026)

| Card | Nota | Prontidão | Veredito | O que o SpecGuard apontou além do comum |
|---|---|---|---|---|
| [C01](rodada-1/C01.md) | 92 | 8 de 10 | Pronta | — |
| [C02](rodada-1/C02.md) | 89 | 7 de 10 | Não está pronta | Falta caso de borda; nenhuma regra diz em quais pedidos o motivo M2 pode ser pedido |
| [C03](rodada-1/C03.md) | 91 | 8 de 10 | Pronta | A RN-007 não diz se o último dia da validade entra |
| [C04](rodada-1/C04.md) | 88 | 7 de 10 | Não está pronta | Falta cenário de erro |
| [C05](rodada-1/C05.md) | 91 | 8 de 10 | Pronta | A RN-013 não tem mensagem de erro |
| [C06](rodada-1/C06.md) | 88 | 7 de 10 | Não está pronta | Falta cenário de erro |
| [C07](rodada-1/C07.md) | 90 | 7 de 10 | Não está pronta | Falta caso de borda da RN-006 |
| [C08](rodada-1/C08.md) | 88 | 7 de 10 | Não está pronta | Falta cenário de erro |

**Comum aos 8 cards:**
- **Problemas (ALTO):** nenhum card diz quem é a dona da história, e nenhum traz requisito não funcional de desempenho e segurança com número.
- **Avisos de tema** (não mexem na nota): dado pessoal, controle de acesso, desempenho e acessibilidade em todos; dependência de serviço externo em C03, C05 e C08; cartão de pagamento em C05.

> 💡 **Nota de estudo:** os cenários estavam bons em todos os cards, e as regras foram seguidas. O que o SpecGuard pegou foi o que costuma faltar quando a atenção está no comportamento: dono, metas não funcionais, mensagem de erro e o "caso que dá errado". É exatamente o que um agente de código decide sozinho quando o card não diz.

## O que mudou entre as rodadas (aprovado pela Letícia em 16/12/2026)

| Achado da rodada 1 | Correção |
|---|---|
| Sem dona da história | Letícia Santana (Analista de Requisitos) no cabeçalho de todos os cards |
| Sem requisito não funcional com número | RNF-01 (até 1 segundo), RNF-02 (0 envios de dados, nada gravado, só dados fictícios) e RNF-03 (WCAG 2.2 AA), nas regras e em todos os cards |
| Avisos de dado pessoal, acesso, serviço externo e cartão | Riscos aceitos para o protótipo, registrados nas regras (seção 9) |
| C02: borda e regra do M2 | Cenário do pedido Promocional com menos de 48 horas; RN-030 |
| C03: último dia da validade | RN-007 agora inclui o último dia |
| C04, C06 e C08: sem cenário de erro | Voo sem preço (RN-031); passageiro com bilhete cancelado (RN-032); opção que lota (RN-033) |
| C05: RN-013 sem mensagem | "Marque a caixa para confirmar." |
| C07: sem borda da RN-006 | Ida que chega no mesmo horário em que a volta parte |

## Rodada 2 · cards v1 depois das correções (16/12/2026)

| Card | Nota | Prontidão | Veredito | Observação |
|---|---|---|---|---|
| [C01](rodada-2/C01.md) | 100 | 10 de 10 | Pronta | — |
| [C02](rodada-2/C02.md) | 100 | 10 de 10 | Pronta | — |
| [C03](rodada-2/C03.md) | 100 | 10 de 10 | Pronta | — |
| [C04](rodada-2/C04.md) | 100 | 10 de 10 | Pronta | — |
| [C05](rodada-2/C05.md) | 100 | 10 de 10 | Pronta | — |
| [C06](rodada-2/C06.md) | 99 | 10 de 10 | Pronta | MÉDIO: a RN-020 não dizia onde entra a RN-032. Resolvido nas regras 0.5 (RN-020 atualizada em 16/12/2026) |
| [C07](rodada-2/C07.md) | 100 | 10 de 10 | Pronta | — |
| [C08](rodada-2/C08.md) | 100 | 10 de 10 | Pronta | — |

## Rodada 3 · só o C06, depois das regras 0.5 (16/12/2026)

| Card | Nota | Prontidão | Veredito | Observação |
|---|---|---|---|---|
| [C06](rodada-3/C06.md) | 100 | 10 de 10 | Pronta | O MÉDIO da rodada 2 foi resolvido: a RN-020 agora inclui a RN-032 |

Os riscos da rodada 1 continuam listados em cada saída, como **Aceito** (com quem decidiu e quando) ou **Tratado** (com o requisito que trata). "Pronta para o time" é o veredito do SpecGuard; a aprovação do card é da dona da história.
