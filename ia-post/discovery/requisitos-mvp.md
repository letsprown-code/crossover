# ia.post — Requisitos do MVP (com critérios em BDD)

Autoria: Letícia Santana, com apoio de IA · Data: 10/12/2026 · Versão: 1.1 (11/12/2026)
Base: [regras de negócio](../regras/regras-de-negocio.md), [decisões](../decisoes/README.md), [design](../design/README.md) e os protótipos em [design/](../design/).
> **Etapa:** em discovery. Esta spec ainda passa pela revisão do SpecGuard contra as regras de negócio; o resultado vai para [revisoes/](../revisoes/).

> Como ler: cada funcionalidade tem **contexto** (o problema), **descrição** (o que o sistema faz), **regras** e **critérios de aceite em BDD** (Dado / Quando / Então).
> Tudo marcado com **[validar]** ainda é sugestão e precisa do ok da Letícia.

## Glossário

| Termo | Significado |
|---|---|
| Conta | O cliente do ia.post: agência, freelancer (PJ) ou empresa com equipe própria. |
| Marca | Cada perfil de rede social que a conta administra (ex.: Viaje Bem Turismo). Uma conta tem várias marcas. |
| Post | Uma publicação de **uma rede** e **um formato** (ex.: Instagram · Reels). |
| Produção | Espaço de quem cria os posts. |
| Aprovação | Espaço de quem aprova (o cliente, um gestor ou o dono da marca). |
| Níveis | **Admin** (pode tudo), **Produtor** (cria e envia) e **Aprovador** (aprova, pede refação, cancela). |
| Fechamento da aprovação | Prazo para aprovar: **1 hora antes** da publicação. |
| Impedimento | Algo que trava o post (ex.: falta material do cliente), sinalizado por quem produz. |

## Situações de um post

Rascunho → Em aprovação → Refação pedida → Aprovado e agendado → Publicado (ou Falhou).
Também: **Expirado** (passou do prazo sem aprovação), **Cancelado** e **Arquivado**.
O **impedimento** não é uma situação: é um selo que fica sobre o post até ser resolvido.

---

## F01 · Entrar no sistema (código por e-mail e escolha do espaço)

**Contexto.** Quem usa o ia.post tem papéis diferentes. Pedir senha aumenta risco e esquecimento. A Letícia decidiu começar com código por e-mail.
**Descrição.** A tela de entrada pergunta quem é a pessoa, pede o e-mail e envia um código de 6 números. O login leva cada pessoa para o seu espaço.

**Regras**
- R1. Primeiro a pessoa escolhe o papel: "Sou empresa" ou "Sou cliente" (decisão de 11/12/2026, substitui "Sou da agência").
- R2. Só quem foi convidado recebe código. A mensagem é a mesma para e-mail cadastrado ou não ("Se o e-mail tiver acesso, enviamos um código"), para não revelar quem tem conta.
- R3. Até 5 tentativas; depois, espera de 15 minutos.
- R4. O código vale por 10 minutos.
- R5. Fase seguinte: app autenticador obrigatório para todos.
- R6. Nada de senha, token ou código fica gravado no Histórico.

```gherkin
Funcionalidade: Entrar com código por e-mail

  Cenário: Pessoa da produção entra com o código certo
    Dado que a Ana foi convidada como Produtor
    E escolheu "Sou empresa"
    Quando ela digita o e-mail e o código de 6 números que recebeu
    Então ela entra no Painel de produção

  Cenário: Cliente escolhe o espaço errado
    Dado que a Carla é Aprovadora
    Quando ela escolhe "Sou empresa" e digita o e-mail dela
    Então o sistema avisa que esse espaço é de quem produz
    E mostra o caminho para o espaço de aprovação

  Cenário: Código errado demais
    Dado que alguém errou o código 5 vezes
    Quando tenta a sexta vez
    Então o sistema pede para tentar de novo em 15 minutos
    E registra as tentativas no Histórico, sem gravar o código
```

## F02 · Espaços separados: Produção e Aprovação

**Contexto.** A Letícia pediu que a visão de quem aprova não se misture com a de quem produz ("são coisas diferentes").
**Descrição.** Dois espaços com menus próprios. Produção: Painel, Criar post, Para refazer, Impedimentos, Agenda e (só Admin) Desempenho da equipe. Aprovação: Para aprovar, Já avaliados e Agenda aprovada. Equipe e permissões e Histórico ficam no rodapé do menu.

**Regras**
- R1. Produtor vê só a Produção. Aprovador vê só a Aprovação. O Admin usa os dois.
- R2. Endereço do outro espaço leva a pessoa de volta para o seu.
- R3. No sistema real, o endereço de entrada é um só; no protótipo, são dois arquivos.
- R4. Na Produção não existe botão de aprovar; na Aprovação não existe reagendar nem arquivar.

```gherkin
Funcionalidade: Cada papel no seu espaço

  Cenário: Produtor tenta abrir a aprovação
    Dado que o Bruno é Produtor
    Quando ele abre o endereço de "Para aprovar"
    Então o sistema leva o Bruno para o Painel de produção

  Cenário: Aprovador não vê o menu da produção
    Dado que a Carla é Aprovadora
    Quando ela entra
    Então o menu mostra só "Para aprovar", "Já avaliados" e "Agenda aprovada"
```

## F03 · Marcas

**Contexto.** Uma conta cuida de várias marcas.
**Descrição.** Seletor de marca no topo do menu. Tudo que aparece na tela é da marca escolhida (exceto o Desempenho, que pode mostrar todas).

**Regras**
- R1. O nome da marca aparece inteiro no seletor (o menu aberto tem largura para nomes longos).
- R2. Trocar de marca não muda a página em que a pessoa está.

```gherkin
Cenário: Trocar de marca
  Dado que a Letícia está no Painel da "Viaje Bem Turismo"
  Quando ela escolhe "Rota Sul Viagens" no seletor
  Então o Painel mostra só os posts da Rota Sul Viagens
```

## F04 · Criar post

**Contexto.** Cada rede e cada formato têm regras próprias. Erros de arquivo só aparecem na hora de publicar, quando já é tarde.
**Descrição.** Tela em duas colunas e prévia à direita. Esquerda: nome interno, rede e formato (com as regras da rede num quadro que abre no "+"), legenda. Direita: arquivos, data e horário. Prévia mostra como o cliente vai ver. Barra fixa embaixo: Salvar rascunho, Sinalizar impedimento, Agendar sem aprovação (só Admin) e Enviar para aprovação.

**Regras**
- R1. A rede vem primeiro; o formato mostra só os daquela rede.
- R2. Instagram: Feed (foto única), Carrossel, Reels, Stories. LinkedIn: Texto, Imagem única, Várias imagens, Carrossel em PDF, Vídeo, Enquete.
- R3. Termômetro de caracteres e hashtags (verde, laranja, vermelho), sempre com número e palavra, não só cor (WCAG 1.4.1).
- R4. Instagram: 2.200 caracteres e no máximo 30 hashtags (bloqueia acima). LinkedIn: 3.000 caracteres; acima de 5 hashtags, aviso sem bloquear.
- R5. A data mostra até quando o cliente pode aprovar (1 hora antes da publicação).
- R6. Sem números nas seções ("1, 2, 3"): decisão da Letícia de 10/12.
- R7. No computador, a tela cabe sem rolar em 1440×900. No celular, rola.

```gherkin
Funcionalidade: Criar post

  Cenário: Formatos mudam com a rede
    Dado que a Ana está em Criar post
    Quando ela escolhe "LinkedIn" na rede
    Então o formato mostra "Texto", "Imagem única", "Várias imagens", "Carrossel (PDF)", "Vídeo" e "Enquete"

  Cenário: Horário sem tempo para aprovar
    Dado que a Ana escolheu publicar daqui a 30 minutos
    Quando ela clica em "Enviar para aprovação"
    Então o sistema não envia
    E explica que a aprovação fecha 1 hora antes da publicação
```

## F05 · Aviso de arquivo recusado

**Contexto.** A Letícia pediu um aviso claro ("Atenção, não conseguimos carregar este arquivo") dizendo o formato e o tamanho certos.
**Descrição.** Quando o arquivo não serve para o formato, ele não entra no post e abre uma janela com o problema e as regras do formato.

**Regras**
- R1. Recusa por: tipo errado, tamanho acima do limite, proporção fora do aceito, vídeo que precisa ser vertical, passar da quantidade máxima.
- R2. Vários arquivos de uma vez: só os que falharam aparecem no aviso; os bons entram.
- R3. As regras mostradas vêm do catálogo do formato escolhido.
- R4. A recusa fica no Histórico.

```gherkin
Funcionalidade: Recusar arquivo que não serve

  Cenário: Imagem pesada demais
    Dado que a Ana escolheu Instagram · Feed: foto única
    Quando ela envia uma imagem de 9,2 MB
    Então a imagem não entra no post
    E aparece "Atenção: não conseguimos carregar este arquivo"
    E a janela diz "O arquivo tem 9,2 MB e o limite é 8 MB"
    E mostra o que o Instagram pede para Feed: foto única

  Cenário: Um arquivo a mais
    Dado que o Feed: foto única já tem 1 imagem
    Quando a Ana envia outra imagem
    Então a segunda imagem é recusada com o aviso de quantidade máxima
```

## F06 · Enviar para aprovação e avisos

**Contexto.** O cliente precisa saber que tem conteúdo esperando, e quem produziu precisa saber da resposta.
**Descrição.** Ao enviar, o post vai para "Em aprovação" e o aprovador recebe aviso no app e por e-mail.

**Regras**
- R1. Avisos: novo conteúdo; lembrete antes de fechar **[validar o tempo]**; refação pedida; aprovado; expirou; publicado; falhou; cancelado; impedimento sinalizado (para o Admin).
- R2. Canais do MVP: e-mail e dentro do app.

```gherkin
Cenário: Cliente recebe o aviso
  Dado que a Ana enviou "Promoção de Natal" para aprovação
  Então a Carla recebe um aviso no app e por e-mail
  E o aviso diz até quando ela pode aprovar
```

## F07 · Aprovar, pedir refação ou cancelar

**Contexto.** A aprovação cobre conteúdo, arquivos, data e horário. Aprovar já agenda.
**Descrição.** Em "Para aprovar", o aprovador vê a lista, os detalhes e a prévia, e escolhe: Aprovar e agendar, Pedir refação (com comentário) ou Cancelar.

**Regras**
- R1. O aprovador **não muda a data**. Se quiser outra, pede refação.
- R2. Pedir refação exige comentário.
- R3. Depois do fechamento, não dá mais para aprovar: o post vira **Expirado**.
- R4. Cancelar: quem produziu, o aprovador ou o Admin. Fica registrado quem, quando e o motivo.

```gherkin
Funcionalidade: Avaliar o post

  Cenário: Aprovar agenda o post
    Dado que "Promoção de Natal" está em aprovação e dentro do prazo
    Quando a Carla clica em "Aprovar e agendar"
    Então o post fica "Aprovado e agendado" para a data proposta
    E a Ana recebe um aviso

  Cenário: Refação sem comentário
    Dado que a Carla abriu "Pedir refação"
    Quando ela tenta enviar sem escrever o comentário
    Então o sistema pede o comentário

  Cenário: Prazo passou
    Dado que o horário de fechamento de "Black Friday" passou
    Então o post fica "Expirado"
    E a Carla não consegue mais aprovar
```

## F08 · Para refazer

**Contexto.** Quem produz precisa achar rápido o que voltou com pedido de ajuste.
**Descrição.** Página com os posts em refação, o que o cliente pediu, quem pediu e quando, e o botão "Ajustar e reenviar".

```gherkin
Cenário: Ajustar e reenviar
  Dado que a Carla pediu refação em "Checklist de viagem"
  Quando o Bruno abre "Para refazer" e clica em "Ajustar e reenviar"
  Então o post abre em Criar post com o pedido da Carla no topo
```

## F09 · Expirado: reagendar ou arquivar

**Descrição.** Post expirado fica no Painel com "Reagendar" (nova data, volta para aprovação) e "Arquivar".

```gherkin
Cenário: Reagendar post expirado
  Dado que "Black Friday" expirou
  Quando a Ana escolhe uma nova data com tempo para aprovar
  Então o post volta para "Em aprovação"
```

## F10 · Duplicar para a outra rede

**Regras**
- R1. Só para post de **arquivo único** (foto ou vídeo) que caiba nas regras da outra rede.
- R2. Carrossel não se duplica: no Instagram são imagens; no LinkedIn, PDF.
- R3. A cópia nasce como rascunho.

```gherkin
Cenário: Carrossel não duplica
  Dado um post de Instagram · Carrossel
  Então a opção "Duplicar para LinkedIn" não aparece
```

## F11 · Admin agenda sem aprovação

**Contexto.** A Letícia decidiu: "Admin pode fazer tudo".
**Regras**
- R1. Botão "Agendar sem aprovação" só para o Admin.
- R2. Fica no Histórico como "Agendou sem aprovação (Admin)" e avisa o autor e o aprovador.

```gherkin
Cenário: Admin pula a aprovação
  Dado que a Letícia é Admin
  Quando ela clica em "Agendar sem aprovação"
  Então o post fica "Aprovado e agendado"
  E o Histórico registra que foi sem aprovação
```

## F12 · Painel de produção (Lista e Colunas/Kanban)

**Descrição.** Tabela com filtro por rede e por situação, e a visão em Colunas (Kanban).

**Regras do Kanban (arrastar)**
- R1. Só dá para arrastar o que pode andar: Rascunho, Refação pedida e Expirado.
- R2. Rascunho ou Refação → Em aprovação: envia ou reenvia, se estiver tudo certo; se faltar algo, mostra o que falta e oferece "Abrir para ajustar".
- R3. Expirado → Em aprovação: abre o reagendar.
- R4. Qualquer outro destino: o cartão volta e o sistema explica (ex.: "Só quem aprova pode mover para Agendado").
- R5. No celular, sem arrastar: os botões continuam valendo.

```gherkin
Funcionalidade: Kanban com arrastar

  Cenário: Arrastar rascunho completo
    Dado um rascunho com arquivo, nome e horário com tempo para aprovar
    Quando a Ana arrasta o cartão para "Em aprovação"
    Então o post é enviado para aprovação

  Cenário: Arrastar para Agendado
    Quando a Ana arrasta um cartão para "Agendado"
    Então o cartão não muda de coluna
    E o sistema diz que só quem aprova pode fazer isso
```

## F13 · Impedimentos

**Contexto.** Posts travam por falta de material, de informação ou de resposta do cliente. Sem registro, isso se perde e o prazo estoura.
**Descrição.** Quem produz sinaliza o impedimento com motivos; a página Impedimentos lista os travados; dá para anotar para o time, avisar o cliente e resolver.

**Regras**
- R1. Sinalizar pelo Criar post (barra de baixo) ou pelo menu "⋯" do post no Painel.
- R2. Dá para marcar **mais de um motivo**. Motivos padrão: falta material do cliente; falta informação do cliente; cliente não responde; briefing incompleto ou mudou; problema técnico; esperando outra pessoa da equipe; direito de imagem ou música pendente.
- R3. **"+ Adicionar"** cria um motivo novo, que passa a aparecer para a equipe.
- R4. O post ganha o selo "Impedido · motivo". O Admin recebe aviso. Fica no Histórico.
- R5. A página Impedimentos mostra os mais antigos primeiro, **há quantos dias** está travado e destaca os travados há mais tempo que o prazo de destaque: 2 dias por padrão, que o Admin pode mudar (decisão de 11/12/2026).
- R6. **Nada vai automático para o cliente.** "Avisar o cliente" abre uma mensagem pronta e editável, com caixinhas do que falta já marcadas a partir dos motivos; a pessoa envia por e-mail (pelo ia.post) ou abre o WhatsApp dela com o texto pronto.
- R7. "Avisar o cliente" aparece só quando o motivo depende do cliente (ou é um motivo criado pela equipe).
- R8. Cada aviso e cada anotação ficam registrados no post e no Histórico.

```gherkin
Funcionalidade: Sinalizar e tratar impedimento

  Cenário: Sinalizar com dois motivos
    Dado que a Ana está no post "Bastidores da equipe"
    Quando ela marca "Falta material do cliente" e "Cliente não responde"
    E clica em "Sinalizar"
    Então o post mostra "Impedido · Falta material do cliente +1"
    E a Letícia recebe um aviso

  Cenário: Motivo novo
    Dado que o motivo não está na lista
    Quando a Ana escreve "Feriado no hotel parceiro" e clica em "+ Adicionar"
    Então o motivo entra marcado
    E aparece na lista nas próximas vezes

  Cenário: Sinalizar sem motivo
    Quando a Ana clica em "Sinalizar" sem marcar nada
    Então o sistema pede pelo menos um motivo

  Cenário: Avisar o cliente com o que falta já marcado
    Dado que "Feriado de Finados" está impedido por "Falta material do cliente"
    Quando a Ana clica em "Avisar o cliente"
    Então a caixinha "As fotos, os vídeos ou o logo para o post" vem marcada
    E a mensagem já lista esse item
    Quando ela marca também "Algumas informações"
    Então a mensagem ganha essa linha

  Cenário: Enviar pelo WhatsApp
    Quando a Ana clica em "Abrir no WhatsApp"
    Então abre o WhatsApp dela com o texto pronto
    E o post registra "último aviso ao cliente por WhatsApp"
```

## F14 · Desempenho da equipe (só Admin)

**Contexto.** A Letícia quer ver a produtividade: quantas peças, aprovação de primeira, refação, cancelamento e impeditivos.
**Descrição.** Cinco números no topo, tabela por pessoa e lista de impeditivos e cancelamentos com motivo. Filtros: 7 dias, 30 dias, tudo; por marca.

**Regras**
- R1. "De primeira" = aprovado sem nenhum pedido de refação.
- R2. A porcentagem considera só peças resolvidas (aprovadas, com refação, canceladas ou com impeditivo).
- R3. "Com impeditivo" soma: impedimentos sinalizados, expirados e falhas ao publicar.
- R4. No protótipo, o histórico de 30 dias é de exemplo.

```gherkin
Cenário: Só o Admin vê
  Dado que a Ana é Produtor
  Quando ela abre o endereço de "Desempenho da equipe"
  Então ela volta para o Painel de produção
```

## F15 · Equipe e permissões

**Regras**
- R1. Nome, cargo e nível. O cargo sugere o nível: Admin → Admin; Especialista → Produtor; Analista → Produtor; Cliente → Aprovador **[validar]**. O Admin pode mudar em exceção.
- R2. Só um Admin master no MVP **[validar]**.

## F16 · Histórico

**Regras**
- R1. Ninguém edita nem apaga (OWASP).
- R2. Não grava senha, token nem código.
- R3. Horário guardado em UTC e mostrado no fuso de Brasília.
- R4. Admin vê tudo; os outros veem o que é deles.

## F17 · Aparência (cada pessoa escolhe as cores)

**Contexto.** A Letícia decidiu deixar todas as paletas disponíveis para cada pessoa escolher a que acha mais legal.
**Descrição.** Ao clicar no próprio nome, no topo da tela, abre o menu do usuário com a seção **Aparência**: as seis paletas com nome e cores. A escolha é pessoal e fica salva.

**Regras**
- R1. Seis paletas prontas (Primavera, Frescor, Costa, Refinada, Calma, Ensolarada) e a opção **Personalizar**, com seletor de qualquer cor.
- R1a. Na cor personalizada, o botão fica **exatamente** na cor escolhida e o texto vira **preto ou branco**, o que tiver mais contraste (um dos dois sempre passa de 4,5:1). Os destaques usam uma versão clarinha da cor, e textos coloridos sobre o branco (prazos, ícones) usam uma versão escurecida até passar de 4,5:1.
- R2. Padrão para quem nunca escolheu: Primavera (confirmado em 11/12/2026).
- R3. A escolha vale só para a própria pessoa e continua depois de sair e entrar de novo.
- R4. Ideia em aberto: o Admin definir a cor padrão da equipe **[validar]**.

```gherkin
Funcionalidade: Escolher a aparência

  Cenário: Escolha pessoal
    Dado que a Ana escolheu "Costa" na Aparência
    Quando o Bruno entra
    Então o Bruno vê a "Primavera", que é o padrão
    E a Ana continua vendo "Costa" quando entra de novo

  Cenário: Cor personalizada clara
    Dado que a Ana escolhe o amarelo #FFE066 em Personalizar
    Então os botões ficam amarelos com texto escuro
    E os prazos aparecem num tom de amarelo escuro, legível sobre o branco
```

## Requisitos não funcionais

| Tema | Requisito |
|---|---|
| Acessibilidade | Contraste mínimo de 4,5:1 para texto e 3:1 para componentes (WCAG 2.2, 1.4.3 e 1.4.11). Cor nunca é o único sinal (1.4.1). Alvos de toque de 44 px. |
| Telas | Testadas no celular (390 px) e no computador (1280 e 1440 px). |
| Privacidade | Fontes do Google hospedadas no próprio servidor no sistema real, para não enviar o IP de quem usa ao Google. Nenhuma mensagem vai ao cliente sem a pessoa revisar. |
| Hospedagem | Cloudflare (Workers, D1, R2, Cron Triggers e Queues). Ver [arquitetura](../arquitetura/README.md). |
| Agendamento | Agendador próprio (as redes não agendam pela API), sem publicar duas vezes. |

## Fontes
- WCAG 2.2: https://www.w3.org/TR/WCAG22/
- Google Fonts, perguntas frequentes e privacidade: https://developers.google.com/fonts/faq e https://developers.google.com/fonts/faq/privacy
- Meta, publicação de conteúdo: https://developers.facebook.com/docs/instagram-platform/content-publishing/
