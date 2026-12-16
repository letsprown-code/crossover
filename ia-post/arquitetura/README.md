# ia.post · Arquitetura do MVP

Versão: 1 · Data: 12/12/2026 · Diagramas no modelo C4 ([c4model.com](https://c4model.com/))

> Siglas: **MVP** (*Minimum Viable Product*, primeira versão que já resolve o problema), **API** (*Application Programming Interface*, porta de comunicação entre sistemas), **ADR** (*Architecture Decision Record*, registro de decisão de arquitetura), **RLS** (*Row-Level Security*, isolamento por linha no banco), **UTC** (horário universal), **RN** (regra de negócio).

> **Para quem chega agora.** Esta página explica de que partes o ia.post é feito, como elas conversam e por que cada escolha foi feita. O motivo de cada escolha está nas [decisões técnicas (ADRs)](../decisoes/README.md#decisões-técnicas-adrs).
> O que ainda não foi confirmado está com borda tracejada nos diagramas e marcado **[validar]** no texto.

Página interativa com os três diagramas (ampliar, baixar SVG), aberta direto no navegador: [diagramas interativos do ia.post](https://letsprown-code.github.io/crossover/ia-post/arquitetura/).

## Resumo em uma frase

Tudo roda no **Cloudflare**: um Worker serve as telas e a API, o **D1** guarda os dados, o **R2** guarda as imagens e os vídeos, e um **agendador** (Cron Trigger + Queues) publica no Instagram e no LinkedIn na hora marcada.

---

## Diagrama C4 Nível 1 (Contexto)

Quem usa o ia.post e com quem ele conversa.

![Diagrama C4 Nível 1 (Contexto) do ia.post](n1-contexto.svg)

Versão em texto (Mermaid):

```mermaid
flowchart TB
  P(["👤 Produtor"]) -->|"cria e envia posts"| S["ia.post (Sistema)"]
  A(["👤 Admin"]) -->|"administra"| S
  C(["👤 Aprovador"]) -->|"aprova pelo login"| S
  S -->|"publica na hora marcada"| IG["Instagram (API da Meta)"]
  S -->|"publica na hora marcada"| LI["LinkedIn (API) [validar acesso]"]
  S -->|"pede o envio"| EM["Serviço de e-mail"]
```

| Quem ou o quê | Tipo | O que faz com o ia.post |
|---|---|---|
| Produtor | Pessoa | Cria os posts, envia para aprovação e sinaliza impedimentos. |
| Aprovador | Pessoa | Entra com login, aprova, pede refação ou cancela. |
| Admin | Pessoa | Pode tudo e vê o desempenho da equipe. |
| ia.post | Sistema em foco | Produção, aprovação, agendamento e publicação. |
| Instagram | Sistema externo (API da Meta) | Recebe o post na hora marcada. |
| LinkedIn | Sistema externo (API) | Recebe o post na hora marcada. **[validar acesso à API]** |
| Serviço de e-mail | Sistema externo | Envia o código de entrada e os avisos. |

## Diagrama C4 Nível 2 (Containers)

As partes do sistema e como se ligam.

![Diagrama C4 Nível 2 (Containers) do ia.post](n2-containers.svg)

Versão em texto (Mermaid):

```mermaid
flowchart LR
  U(["👤 Pessoas"]) -->|"usa"| W["Aplicação web (Worker)"]
  W -->|"chama"| API["API (Worker)"]
  API -->|"lê e grava"| DB[("Banco D1")]
  API -->|"guarda arquivos"| R2[("Arquivos R2")]
  API -->|"código e avisos"| EM["Serviço de e-mail [validar qual]"]
  CR["Agendador (Cron Trigger)"] -->|"busca os agendados"| DB
  CR -->|"põe na fila"| Q[["Fila (Queues)"]]
  Q --> PUB["Publicador (Worker)"]
  PUB -->|"publica"| IG["Instagram (API da Meta)"]
  PUB -->|"publica"| LI["LinkedIn (API) [validar acesso]"]
  PUB -->|"registra o resultado"| DB
```

| Container | Tecnologia | Responsabilidade |
|---|---|---|
| Aplicação web | Worker com arquivos estáticos | As telas de Produção e de Aprovação. |
| API | Worker | Regras de negócio, login por código e permissões por nível. |
| Banco de dados | D1 (SQL) | Contas, marcas, pessoas, posts, aprovações, impedimentos e histórico. |
| Arquivos | R2 | Imagens e vídeos dos posts, com um link que a rede consegue baixar. |
| Agendador | Cron Trigger | A cada minuto, procura os posts aprovados cuja hora chegou e os põe na fila. |
| Publicador | Worker + Queues | Lê a fila, chama a API da rede, tenta de novo se falhar e registra o resultado. |

| De → para | O que passa |
|---|---|
| Pessoas → Aplicação web | Uso pelo navegador, no celular ou no computador. |
| Aplicação web → API | Todas as ações da tela. |
| API → Banco de dados | Lê e grava. Toda consulta filtra pela conta (ver ADR-002). |
| API → Arquivos | Guarda os arquivos enviados, depois de conferir formato e tamanho. |
| API → Serviço de e-mail | Código de entrada e avisos. |
| Agendador → Banco de dados | Busca os posts "Aprovado e agendado" da hora. |
| Agendador → Publicador | Põe cada post na fila. |
| Publicador → Instagram / LinkedIn | Publica. |
| Publicador → Banco de dados | Registra "Publicado" ou "Falhou" e o histórico. |

## Fluxo dinâmico · do envio à publicação

A ordem dos passos, uma raia por participante.

![Fluxo dinâmico do ia.post, do envio à publicação](fluxo-publicacao.svg)

1. **Confere o post.** A API confere as regras do formato (RN-018 a RN-030) e se ainda há tempo para aprovar (RN-032, RN-033).
2. **Avalia.** O Aprovador recebe aviso no app e por e-mail (RN-055 a RN-058) e avalia conteúdo, arquivos e data.
   - Se pede refação, o post volta para o Produtor, que ajusta e reenvia (RN-035, RN-036).
3. **Agenda.** Aprovar já agenda (RN-034).
4. **Põe na fila.** Na hora marcada, o agendador põe o post na fila.
5. **Publica na rede.** O publicador chama a API da rede. No Instagram são dois passos: criar o contêiner de mídia e publicá-lo ([Meta, publicação de conteúdo](https://developers.facebook.com/docs/instagram-platform/content-publishing/)).
   - Se falha, a fila tenta de novo. Esgotadas as tentativas, o post fica "Falhou".
6. **Registra e avisa.** O resultado vai para o histórico (RN-063 a RN-066), e o autor recebe aviso.

---

## Regras de arquitetura

| Regra | Por quê |
|---|---|
| **Toda consulta ao banco filtra pela conta.** Nenhuma rota lê dado sem a conta da pessoa logada. Há teste automático que tenta ler dado de outra conta e precisa falhar. | O D1 não tem isolamento por linha no próprio banco (ADR-002). |
| **Um post nunca é publicado duas vezes** (RN-070). Antes de chamar a rede, o publicador marca o post como "publicando" numa operação única no banco. Se o post já não estiver "Aprovado e agendado", ele não publica. | A fila pode entregar a mesma mensagem mais de uma vez quando tenta de novo. |
| **Horários em UTC no banco**, mostrados no fuso de Brasília (RN-065). | Evita erro de fuso e de horário de verão. |
| **Nenhum segredo no código nem no histórico** (RN-064). Chaves da Meta, do LinkedIn e do e-mail ficam nos segredos do Worker. | Segurança (OWASP). |
| **Fontes hospedadas no próprio sistema.** | Não enviar o IP de quem usa ao Google. **[validar]** |
| **Nenhuma mensagem automática ao cliente** (RN-051). | Quem conhece o cliente decide o que mandar. |

## Integrações e o que cada rede exige

| Rede | O que é preciso | Situação em 12/12/2026 |
|---|---|---|
| Instagram (Meta) | App na Meta for Developers, ligado ao portfólio da empresa, com o caso de uso de Instagram. Para publicar só nas contas da própria empresa, basta o acesso padrão. Para publicar em contas de clientes, o app passa pela revisão da Meta e a empresa precisa estar verificada ([Meta, revisão de app](https://developers.facebook.com/docs/instagram-platform/app-review)). | App "ia.post" criado e ligado ao portfólio da empresa, que já é verificada. Falta o caso de uso de Instagram, a política de privacidade e a revisão. |
| LinkedIn | A API de gestão de páginas é só para organização registrada, com página da empresa verificada por um administrador. O acesso começa no nível de Desenvolvimento ([LinkedIn, revisão de acesso](https://learn.microsoft.com/en-us/linkedin/marketing/community-management-app-review)). | Ainda não pedido. **[validar]** |
| E-mail | Um serviço de envio com o domínio da empresa. | Serviço ainda não escolhido. **[validar]** |

## O que fica para depois

- LinkedIn entra depois que o acesso à API for liberado.
- WhatsApp automático: cada mensagem fora da janela de 24 horas é um modelo pago pela Meta. Hoje o ia.post só abre o WhatsApp da própria pessoa com o texto pronto (RN-051).
- PostgreSQL no lugar do D1, se o número de clientes exigir isolamento no banco (ADR-002).
