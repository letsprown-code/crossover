# Contrato do case "Do pedido ao card"

Regras para qualquer agente de IA que trabalhe nesta pasta. Valem junto com o [`AGENTS.md`](../AGENTS.md) e o [`CLAUDE.md`](../CLAUDE.md) da raiz.

## Fonte única da verdade

| Assunto | Arquivo |
|---|---|
| Regras de negócio, motivos (M1 a M8), requisitos não funcionais e riscos aceitos | [`02-regras/regras-de-negocio.md`](02-regras/regras-de-negocio.md) |
| Pedidos, voos, preços e datas usados no protótipo | [`03-cards/dados-de-teste.md`](03-cards/dados-de-teste.md) |
| Padrões do protótipo (PP-1 a PP-7) | [`03-cards/epico.md`](03-cards/epico.md) |
| O que cada card pede | [`03-cards/v1/`](03-cards/v1/) |

Não invente regra, texto de tela, dado, preço ou data fora desses arquivos. O que faltar vira **[validar]** e vai para a Letícia.

## Para o agente que implementa um card

1. Leia o card inteiro, o épico (Padrões do protótipo) e os dados de teste.
2. Faça só o que o card pede. Respeite o "Fora do escopo" e o PP-7: código de cards anteriores só muda quando o card diz qual parte muda.
3. Trabalhe uma subtarefa por vez, na ordem [Dados] → [Regras] → [Tela].
4. Rode `node --test` na pasta `prototipo` antes de dizer que terminou. Se o Node não estiver instalado, avise e não instale nada sem pedir.
5. A subtarefa [Conferência] é da Letícia. Não marque o card como conferido.

## Dados e privacidade

- Todos os dados são fictícios. Nunca use nome, CPF, telefone, e-mail ou cartão reais.
- O protótipo não envia dados para fora da página e não grava nada no navegador (RNF-02).

## Git

Sem commit, push ou pull request sem o "aprovado" da Letícia. Sempre em branch.
