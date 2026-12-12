# ia.post · Produzir, aprovar e agendar posts no Instagram e no LinkedIn

> 📌 **Transparência:** marcas, pessoas, posts e datas dos protótipos e exemplos são **fictícios**. Nenhum dado real de cliente faz parte deste case.

## O problema
Quem produz conteúdo para várias marcas perde tempo com aprovação espalhada em WhatsApp e e-mail, post aprovado que não é agendado e arquivo que a rede recusa na hora de publicar.

## A solução
Um sistema web com dois espaços separados:
- **Produção:** a equipe cria o post, com as regras de cada rede e formato na tela, e envia para aprovação.
- **Aprovação:** o cliente entra com login, aprova ou pede refação. **Aprovar já agenda**, e o ia.post publica sozinho na hora marcada.

E mais: impedimentos registrados ("falta material do cliente"), Kanban com movimentos permitidos e um painel de desempenho da equipe para o Admin.

## O que este case mostra
| Área | Onde ver |
|---|---|
| Regras de negócio com código e fonte | [regras/regras-de-negocio.md](regras/regras-de-negocio.md) |
| Requisitos com critérios de aceite em BDD (Gherkin) | [discovery/requisitos-mvp.md](discovery/requisitos-mvp.md) |
| Arquitetura C4 e fluxo de publicação | [arquitetura/README.md](arquitetura/README.md) |
| Decisões com o porquê (produto e ADRs) | [decisoes/README.md](decisoes/README.md) |
| Design de produto e protótipos navegáveis | [design/README.md](design/README.md) |
| Benchmark | [discovery/benchmark-mlabs.md](discovery/benchmark-mlabs.md) |
| Revisão das specs com o SpecGuard | [revisoes/](revisoes/README.md) |

## Situação
| Etapa | Situação | Data |
|---|---|---|
| Regras de negócio (RN-001 a RN-072) | Rascunho 0.2; 5 regras com [validar] | 11/12/2026 |
| Requisitos F01 a F17 com BDD | Em discovery; revisão do SpecGuard a fazer | 11/12/2026 |
| Protótipos de Produção e de Aprovação | Navegáveis, com dados de exemplo | 11/12/2026 |
| Arquitetura do MVP (C4 + ADRs) | Versão 1 | 12/12/2026 |
| App na Meta | Criado, em modo de desenvolvimento | 12/12/2026 |
| Sistema (código) | A começar | — |

## Como as pastas se organizam
A pasta diz em que etapa a coisa está.

| Pasta | O que guarda | Etapa |
|---|---|---|
| `regras/` | Regras de negócio e glossário | Vale para tudo |
| `discovery/` | Requisitos e pesquisas ainda em discussão; [em-aberto.md](discovery/em-aberto.md) lista o que falta decidir | Em discussão |
| `docs/` | Specs aprovadas, uma por funcionalidade (vazia até a primeira aprovação) | Decidido |
| `decisoes/` | Decisões de produto e técnicas, com data e porquê | Histórico |
| `arquitetura/` | Diagramas C4 e regras de arquitetura | Decidido |
| `design/` | Princípios de design e protótipos | Decidido |
| `revisoes/` | Saídas do SpecGuard | Histórico |

## Como foi feito
Produto, requisitos e design pela **Letícia Santana**, com apoio de agentes de IA sob revisão humana. As specs são revisadas com o **SpecGuard**, skill de revisão de requisitos criada pela Letícia.

> 💡 **Nota de estudo:** regra de negócio com código (`RN-012`) permite rastrear cada cenário de teste até a regra que ele prova, e cada regra até a decisão que a criou.
