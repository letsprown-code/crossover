# ia.post · Decisões e motivos

Registro de tudo que foi decidido, com o porquê. Decisão antiga não se apaga: a nova diz o que substitui.
**Quem decidiu:** Letícia Santana, dona do produto, salvo quando marcado **[validar]** (sugestão ainda não confirmada). Ela trabalha com apoio de IA, sempre com revisão humana.

Duas partes: [decisões de produto](#decisões-de-produto), em ordem de data, e [decisões técnicas (ADRs)](#decisões-técnicas-adrs), uma por arquivo.

## Decisões de produto

### 10/12/2026 · Produto e regras

| Decisão | Por quê | Base / boa prática |
|---|---|---|
| O ia.post é um **sistema web**, não site nem skill | Tem login, várias pessoas, permissões, agendamento e histórico | — |
| Redes do MVP: **Instagram e LinkedIn**. Substitui "só Instagram" (set/2026) | São as redes dos clientes da Letícia | APIs oficiais da Meta e do LinkedIn (fontes no briefing) |
| **Um post = uma rede + um formato** | Cada rede e formato têm regras próprias; carrossel do Instagram (imagens) e do LinkedIn (PDF) não são iguais | — |
| Formulário em cascata: rede → formato → regras na tela → arquivos com checagem → legenda → data | Evita erro na hora de publicar | — |
| O aprovador **entra com login**. Substitui "aprovador por link, sem login" (quadro C4) | Segurança e registro de quem aprovou | NIST RBAC |
| O aprovador **não muda a data**; pede refação | A data faz parte do que se aprova; quem produz é quem agenda | — |
| Depois do prazo, **não aprova mais**: vira Expirado | Post de data marcada (ex.: feriado) perde sentido depois | — |
| Aprovação fecha **1 hora antes** **[validar]** | Tempo para o sistema preparar e avisar se algo falhar | Sugestão da IA |
| Cancelam: quem produziu, aprovador e Admin | Pedido da Letícia | — |
| Duplicar só arquivo único que caiba na outra rede | Carrossel não é compatível entre as redes | — |
| Termômetro de legenda verde/laranja/vermelho, com número e palavra | Ajuda a escrever dentro do limite; cor não pode ser o único sinal | WCAG 1.4.1 |
| Hashtags: Instagram bloqueia acima de 30; LinkedIn só avisa acima de 5 | Limite oficial do Instagram; LinkedIn não tem limite oficial | Documentação Meta; recomendações de mercado |
| Avisos por **e-mail e dentro do app** | Canais do MVP | — |
| Login por **código no e-mail**; autenticador obrigatório para todos na fase seguinte | Simples agora; mais seguro depois | NIST SP 800-63B-4 (código por e-mail é considerado mais fraco) |
| Níveis Admin, Produtor e Aprovador; cargo sugere o nível | Pedido da Letícia: cargo e permissão têm correlação | NIST RBAC |
| **Admin pode fazer tudo**, inclusive agendar sem aprovação | Decisão da Letícia | Fica registrado no Histórico |
| Histórico de eventos importantes, sem edição | Rastreabilidade | OWASP (registro sem senha/token, em UTC) |
| Hospedagem no **Cloudflare** | Decisão da Letícia | — |
| Agendador próprio para todas as redes | Nenhuma das redes pesquisadas agenda pela API | Documentação das redes (briefing) |

### 10/12/2026 (noite) · Telas e protótipo

| Decisão | Por quê | Base / boa prática |
|---|---|---|
| Protótipo **navegável** | A Letícia é visual e precisa ver para decidir | — |
| Design **bem minimalista**, com tabelas/colunas e filtro por rede | O primeiro protótipo estava "bagunçado" | Princípios de Dieter Rams ("menos, porém melhor") |
| **Gaveta lateral** (menu que abre e fecha) e seletor de marca no topo | Referência do mLabs | Benchmark ([benchmark-mlabs.md](../discovery/benchmark-mlabs.md)) |
| **Produção e Aprovação em espaços separados** (dois protótipos) | "Não pode botar o que é para aprovar na mesma visão de quem está produzindo" | — |
| Página **Para refazer** na Produção | Quem produz precisa achar o que voltou | — |
| Criar post antes de Para refazer no menu | Pedido da Letícia | — |
| **Desempenho da equipe** só para o Admin | Ver peças, aprovação de primeira, refação, cancelamento e impeditivos | — |
| Seletor de marca mais largo | Nome da marca estava cortado | — |
| **Criar post no estilo do mLabs**: duas colunas, prévia em painel cinza, barra de ações fixa embaixo, regras da rede num "+" | A versão em caixas ficou "embolada"; não precisar rolar para enviar | Benchmark mLabs; padrão de mercado (Buffer, Later, Hootsuite) |
| **Sem números** nas seções (1, 2, 3) | Pedido da Letícia; também afasta a tela da identidade do mLabs | — |
| Sem resumo na barra de baixo | A prévia ao lado já mostra tudo | Decisão da Letícia |
| Cuidado para **não copiar** o mLabs | Copiamos padrões de tela, nunca cores, textos, ícones ou marca | Benchmark com "copia, mas não faz igual" |
| **Aviso de arquivo recusado** em janela, com o problema e as regras do formato | Pedido da Letícia | — |
| **Kanban com arrastar** só nos movimentos permitidos | O status depende da aprovação; produção não pode mover para Agendado | — |
| **Sinalizar impedimento** com vários motivos e "+" para motivo novo | Pedido da Letícia | — |
| Página **Impedimentos** e **Avisar o cliente** com mensagem pronta e editável (e-mail ou WhatsApp da pessoa) | Mensagem automática ao cliente pode soar como cobrança; quem conhece o cliente decide; WhatsApp automático exige API paga **[validar custo]** | Decisão da Letícia após sugestão do IA |
| Caixinhas do que falta **já marcadas** com os motivos identificados | Pedido da Letícia | — |
| Login começa com **"Sou da agência / Sou cliente"** | O login se adapta a quem entra | Pedido da Letícia |
| Proposta: trocar por **"Crio os posts / Aprovo os posts"** **[validar]** | Serve também a freelancer (PJ) e empresa com equipe própria | Sugestão da IA |
| Fonte: **Google Sans** | Escolha da Letícia após comparar opções do catálogo do Google Fonts | Google Fonts (uso comercial liberado) |
| Cor provisória: **Primavera (Lavanda #D3D3FF + Amarelo pastel)** **[validar]** | Combinação recomendada pelo Figma; mantém o lavanda escolhido no começo | Figma "Significados das cores"; contraste WCAG |
| Seletor de cores na barra do protótipo | A Letícia quer ver ao vivo antes de decidir | — |
| Proposta: **Aparência** no menu do usuário, cada pessoa escolhe a cor **[validar]** | Ideia da Letícia; só paletas que passaram no contraste | WCAG 2.2 |
| **Aparência aprovada e feita:** menu do usuário com as seis paletas; escolha pessoal e salva; padrão Primavera. Substitui a proposta acima e as bolinhas da barra de demonstração | "Deixa a pessoa escolher qual acha mais legal" (Letícia) | WCAG 2.2 (todas as paletas passam no contraste) |
| **Personalizar com qualquer cor:** o botão fica na cor escolhida e o texto vira preto ou branco automaticamente. Substitui "sem seletor de cor livre" | Ideia da Letícia: "se a cor for clara, o texto fica escuro" | WCAG 2.2, 1.4.3 (entre preto e branco, um sempre passa de 4,5:1) |
| No sistema real, **hospedar as fontes** no próprio Cloudflare **[validar]** | Evita enviar o IP de quem usa ao Google | FAQ de privacidade do Google Fonts; caso de Munique (GDPR, 2022) |

### 11/12/2026 · Confirmações e ajustes

| Decisão | Por quê | Base / boa prática |
|---|---|---|
| Login com **"Sou empresa / Sou cliente"**. Substitui "Sou da agência / Sou cliente" e a proposta "Crio os posts / Aprovo os posts" | Serve para agência, autônomo e empresa com equipe própria | Decisão da Letícia |
| Confirmados: aprovação fecha **1 hora antes**; **5 tentativas** de código com espera de **15 minutos**; código vale **10 minutos**; paleta **Primavera** como padrão; "aprovado de primeira" = sem nenhum pedido de refação | Tiram a marca [validar] das regras RN-013, RN-014, RN-032, RN-060 e RN-068 | Decisão da Letícia |
| O prazo de destaque do impedimento é **2 dias por padrão** e o **Admin pode mudar** (RN-072). Substitui "2 dias fixos" | Cada equipe tem um ritmo; o Admin calibra | Decisão da Letícia |
| Logo "ia.post" clicável, leva para a página inicial do espaço | Padrão que as pessoas esperam | Pedido da Letícia |
| Regras de negócio com código (`RN-001`…), no padrão do SpecGuard, e specs revisadas pelo SpecGuard | Spec correta e completa antes do time de desenvolvimento | SpecGuard (`references/regras-de-negocio.md`) |
| Pastas por etapa: `discovery/` (em discussão), `docs/` (aprovado), `regras/`, `decisoes/`, `arquitetura/`, `design/`, `revisoes/` | Saber onde está cada coisa e em que etapa | Fluxo do SpecGuard do GitHub ao Jira |

### 12/12/2026 · Integrações e infraestrutura

| Decisão | Por quê | Base / boa prática |
|---|---|---|
| App próprio do ia.post na Meta, ligado ao portfólio da empresa | Ver [ADR-005](adr-005-app-meta-proprio.md) | Meta for Developers |
| Banco **D1** no MVP | Ver [ADR-002](adr-002-banco-d1.md) | Cloudflare D1 |

## Decisões técnicas (ADRs)

Cada ADR (registro de decisão de arquitetura) diz o contexto, a decisão, o porquê, o que se perde e quando rever.

| Código | Decisão | Situação |
|---|---|---|
| [ADR-001](adr-001-cloudflare.md) | Tudo no Cloudflare | Aceita |
| [ADR-002](adr-002-banco-d1.md) | Banco D1 no MVP, com isolamento por conta no código | Aceita |
| [ADR-003](adr-003-agendador.md) | Agendador próprio: Cron Trigger + Queues | Aceita |
| [ADR-004](adr-004-arquivos-r2.md) | Imagens e vídeos no R2 | Aceita |
| [ADR-005](adr-005-app-meta-proprio.md) | App próprio do ia.post na Meta | Aceita |
