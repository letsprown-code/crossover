# ia.post · Regras de negócio

Versão: rascunho 0.2 · Data: 11/12/2026 · Dona do produto: Letícia Santana

> **Como ler.** Cada regra tem um código (`RN-001`) que nunca muda nem é reaproveitado. A coluna **Fonte** diz de onde a regra saiu: a funcionalidade em [requisitos](../discovery/requisitos-mvp.md) (`F04 R2` = funcionalidade F04, regra 2) ou a decisão registrada em [decisões](../decisoes/README.md).
> Regra marcada **[validar]** ainda é sugestão: não foi confirmada pela dona do produto e pode mudar.
> Regra nova entra no fim do seu grupo. Regra que muda não é apagada: ganha a marca "Substituída por RN-XXX".

> 📌 **Transparência:** marcas, pessoas e datas dos exemplos são fictícias.

## Glossário

| Termo | Significado |
|---|---|
| Conta | Quem contrata o ia.post: agência, profissional autônomo (PJ) ou empresa com equipe própria. |
| Marca | Um perfil de rede social que a conta administra. Uma conta tem várias marcas. |
| Post | Uma publicação de **uma rede** e **um formato** (ex.: Instagram · Reels). |
| Produção | Espaço de quem cria os posts. |
| Aprovação | Espaço de quem aprova os posts. |
| Admin, Produtor, Aprovador | Os três níveis de acesso. |
| Fechamento da aprovação | Último momento em que o post ainda pode ser aprovado. |
| Impedimento | Algo que trava o post. É um selo sobre o post, não uma situação. |
| Histórico | Registro dos eventos importantes. Ninguém edita nem apaga. |

## Situações de um post

| Situação | Quando |
|---|---|
| Rascunho | Criado, ainda não enviado. |
| Em aprovação | Enviado, esperando o aprovador. |
| Refação pedida | O aprovador pediu ajuste. |
| Aprovado e agendado | Aprovado; vai ser publicado na data marcada. |
| Publicado | A rede confirmou a publicação. |
| Falhou | A rede recusou ou não respondeu. |
| Expirado | Passou do fechamento sem aprovação. |
| Cancelado | Alguém com permissão cancelou. |
| Arquivado | Saiu da lista de trabalho. |

---

## 1. Acesso e espaços

| Código | Regra | Fonte |
|---|---|---|
| RN-001 | Toda pessoa tem um nível: **Admin**, **Produtor** ou **Aprovador**. | F15 R1 · decisão 10/12 |
| RN-002 | O Produtor usa só o espaço de Produção. O Aprovador usa só o espaço de Aprovação. O Admin usa os dois. | F02 R1 |
| RN-003 | Se a pessoa abrir o endereço de um espaço que não é o dela, então o sistema a leva para a página inicial do espaço dela. | F02 R2 |
| RN-004 | O espaço de Produção não tem ação de aprovar. O espaço de Aprovação não tem ação de reagendar nem de arquivar. | F02 R4 |
| RN-005 | O **Admin pode fazer tudo** que os outros níveis fazem. | Decisão 10/12 |
| RN-006 | O cargo sugere o nível: Admin → Admin; Especialista e Analista → Produtor; Cliente → Aprovador. O Admin pode mudar o nível como exceção. **[validar]** | F15 R1 |
| RN-007 | Cada conta tem **um só Admin master** no MVP. **[validar]** | F15 R2 |
| RN-008 | O aprovador entra com login. Não existe aprovação por link sem login. Substitui "aprovador por link, sem login". | Decisão 10/12 |

## 2. Entrada no sistema

| Código | Regra | Fonte |
|---|---|---|
| RN-009 | A entrada é por **código de 6 números enviado por e-mail**. Não existe senha no MVP. | F01 · decisão 10/12 |
| RN-010 | Antes do e-mail, a pessoa diz quem é: **"Sou empresa"** ou **"Sou cliente"**. Substitui "Sou da agência / Sou cliente" (10/12). | F01 R1 · decisão 11/12 |
| RN-011 | ~~Proposta: "Crio os posts" ou "Aprovo os posts".~~ Não adotada: substituída pela RN-010. | F01 R1 · decisão 11/12 |
| RN-012 | Só quem foi convidado recebe código. A mensagem é sempre a mesma, com e-mail cadastrado ou não: "Se o e-mail tiver acesso, enviamos um código". | F01 R2 |
| RN-013 | Limite de **5 tentativas** de código. Se passar, então a pessoa espera **15 minutos**. | F01 R3 |
| RN-014 | O código vale por **10 minutos**. | F01 R4 |
| RN-015 | Na fase seguinte ao MVP, o app autenticador passa a ser obrigatório para todos. | F01 R5 · decisão 10/12 |

## 3. Marcas

| Código | Regra | Fonte |
|---|---|---|
| RN-016 | Tudo que aparece na tela é da marca escolhida. Exceção: o Desempenho da equipe pode mostrar todas as marcas. | F03 |
| RN-017 | Trocar de marca não muda a página em que a pessoa está. | F03 R2 |

## 4. Criar post

| Código | Regra | Fonte |
|---|---|---|
| RN-018 | **Um post = uma rede + um formato.** | Decisão 10/12 |
| RN-019 | A rede é escolhida primeiro. A lista de formatos mostra só os daquela rede. | F04 R1 |
| RN-020 | Formatos do Instagram: Feed (foto única), Carrossel, Reels e Stories. | F04 R2 |
| RN-021 | Formatos do LinkedIn: Texto, Imagem única, Várias imagens, Carrossel em PDF, Vídeo e Enquete. | F04 R2 |
| RN-022 | Legenda do Instagram: até **2.200 caracteres** e **30 hashtags**. Se passar de um dos dois, então o post não é enviado. | F04 R4 · Meta (Instagram) |
| RN-023 | Legenda do LinkedIn: até **3.000 caracteres**. Se tiver **mais de 5 hashtags**, então o sistema avisa, mas não bloqueia. | F04 R4 |
| RN-024 | O contador da legenda usa três faixas: verde até 80% do limite, laranja de 80% a 100% e vermelho acima. Cada faixa mostra número e palavra, nunca só a cor. **[validar o ponto de 80%]** | F04 R3 · WCAG 2.2, 1.4.1 |
| RN-025 | Só o Admin vê a ação "Agendar sem aprovação". | F11 R1 |

## 5. Arquivos

| Código | Regra | Fonte |
|---|---|---|
| RN-026 | Um arquivo é recusado quando: o tipo está errado, o tamanho passa do limite, a proporção está fora do aceito, o vídeo precisa ser vertical e não é, ou o post já tem a quantidade máxima. | F05 R1 |
| RN-027 | Se um arquivo é recusado, então ele não entra no post e o sistema mostra o problema e as regras do formato escolhido. | F05 · decisão 10/12 (noite) |
| RN-028 | Se vários arquivos são enviados de uma vez, então só os recusados aparecem no aviso. Os outros entram no post. | F05 R2 |
| RN-029 | Instagram · Feed (foto única): 1 imagem JPEG, até 8 MB, proporção de 4:5 a 1.91:1. | Briefing · Meta (IG User Media) |
| RN-030 | Especificações de Reels, Stories, Vídeo do LinkedIn e Carrossel em PDF. **[validar: ainda não definidas]** | Briefing |
| RN-031 | Toda recusa de arquivo fica no Histórico. | F05 R4 |

## 6. Aprovação e prazos

| Código | Regra | Fonte |
|---|---|---|
| RN-032 | A aprovação fecha **1 hora antes** da publicação. | Decisão 10/12 · confirmada em 11/12 |
| RN-033 | Se o horário escolhido não deixa tempo para aprovar, então o post não é enviado e o sistema explica o prazo. | F04 cenário "Horário sem tempo para aprovar" |
| RN-034 | Aprovar cobre o conteúdo, os arquivos, a data e o horário. **Aprovar já agenda.** | F07 · decisão 10/12 |
| RN-035 | O aprovador **não muda a data**. Se quiser outra, ele pede refação. | F07 R1 · decisão 10/12 |
| RN-036 | Pedir refação exige comentário. | F07 R2 |
| RN-037 | Se o fechamento passa sem aprovação, então o post vira **Expirado** e não pode mais ser aprovado. | F07 R3 · decisão 10/12 |
| RN-038 | Post Expirado pode ser **reagendado** (nova data com tempo para aprovar, volta para Em aprovação) ou **arquivado**. | F09 |
| RN-039 | Podem cancelar: quem produziu o post, o Aprovador e o Admin. O cancelamento registra quem, quando e o motivo. | F07 R4 · decisão 10/12 |
| RN-040 | Se o Admin agenda sem aprovação, então o Histórico registra "Agendou sem aprovação (Admin)" e o autor e o aprovador recebem aviso. | F11 R2 |

## 7. Painel e Kanban

| Código | Regra | Fonte |
|---|---|---|
| RN-041 | No Kanban, só podem ser arrastados os posts em Rascunho, Refação pedida e Expirado. | F12 R1 |
| RN-042 | Arrastar Rascunho ou Refação pedida para Em aprovação envia o post. Se faltar algo, então o post não é enviado e o sistema mostra o que falta. | F12 R2 |
| RN-043 | Arrastar Expirado para Em aprovação abre o reagendamento. | F12 R3 |
| RN-044 | Qualquer outro movimento é recusado: o cartão volta e o sistema explica o porquê. | F12 R4 |
| RN-045 | Duplicar para a outra rede só vale para post de **arquivo único** que caiba nas regras da outra rede. Carrossel não se duplica. A cópia nasce como Rascunho. | F10 R1 a R3 · decisão 10/12 |

## 8. Impedimentos

| Código | Regra | Fonte |
|---|---|---|
| RN-046 | Para sinalizar um impedimento, é preciso marcar **pelo menos um motivo**. Pode marcar mais de um. | F13 R2 |
| RN-047 | Motivos padrão: falta material do cliente; falta informação do cliente; cliente não responde; briefing incompleto ou mudou; problema técnico; esperando outra pessoa da equipe; direito de imagem ou música pendente. | F13 R2 |
| RN-048 | Um motivo novo, criado com "+ Adicionar", passa a aparecer para toda a equipe. | F13 R3 |
| RN-049 | O post impedido mostra o selo "Impedido · motivo". O Admin recebe aviso. O impedimento fica no Histórico. | F13 R4 |
| RN-050 | A lista de impedimentos mostra os mais antigos primeiro, com há quantos dias cada post está travado. Posts travados há mais tempo que o prazo de destaque ficam em destaque. | F13 R5 |
| RN-072 | O prazo de destaque do impedimento é **2 dias** por padrão. O **Admin pode mudar** esse prazo para a conta. | Decisão 11/12 |
| RN-051 | **Nenhuma mensagem vai ao cliente sem a pessoa revisar.** "Avisar o cliente" abre uma mensagem pronta e editável, enviada por e-mail ou pelo WhatsApp da própria pessoa. | F13 R6 · decisão 10/12 (noite) |
| RN-052 | Na mensagem ao cliente, os itens que faltam já vêm marcados a partir dos motivos do impedimento. | F13 cenário · decisão 10/12 (noite) |
| RN-053 | "Avisar o cliente" só aparece quando o motivo depende do cliente ou foi criado pela equipe. | F13 R7 |
| RN-054 | Cada aviso ao cliente e cada anotação ficam registrados no post e no Histórico. | F13 R8 |

## 9. Avisos

| Código | Regra | Fonte |
|---|---|---|
| RN-055 | Os avisos do MVP vão por **e-mail** e **dentro do app**. | F06 R2 · decisão 10/12 |
| RN-056 | Eventos que geram aviso: post enviado para aprovação, refação pedida, aprovado, expirado, publicado, falhou, cancelado e impedimento sinalizado (este, para o Admin). | F06 R1 |
| RN-057 | Lembrete ao aprovador antes do fechamento da aprovação. **[validar o tempo]** | F06 R1 |
| RN-058 | O aviso de post enviado diz até quando o aprovador pode aprovar. | F06 cenário |

## 10. Desempenho da equipe

| Código | Regra | Fonte |
|---|---|---|
| RN-059 | Só o Admin vê o Desempenho da equipe. | F14 |
| RN-060 | "Aprovado de primeira" = aprovado sem nenhum pedido de refação. | F14 R1 · confirmada em 11/12 |
| RN-061 | As porcentagens contam só peças resolvidas: aprovadas, com refação, canceladas ou com impeditivo. | F14 R2 |
| RN-062 | "Com impeditivo" soma impedimentos sinalizados, posts expirados e falhas ao publicar. | F14 R3 |

## 11. Histórico e dados

| Código | Regra | Fonte |
|---|---|---|
| RN-063 | Ninguém edita nem apaga o Histórico. | F16 R1 · OWASP Logging Cheat Sheet |
| RN-064 | O Histórico nunca guarda senha, token ou código de acesso. | F01 R6 · F16 R2 · OWASP |
| RN-065 | Horários são guardados em UTC e mostrados no fuso de Brasília. | F16 R3 |
| RN-066 | O Admin vê o Histórico inteiro. Os outros níveis veem só o que é deles. | F16 R4 |

## 12. Aparência

| Código | Regra | Fonte |
|---|---|---|
| RN-067 | Cada pessoa escolhe a própria aparência: uma de seis paletas ou uma cor livre. A escolha vale só para ela e continua salva. | F17 R1 e R3 · decisão 10/12 (noite) |
| RN-068 | Quem nunca escolheu vê a paleta **Primavera**. | F17 R2 · confirmada em 11/12 |
| RN-069 | Na cor livre, o texto do botão vira preto ou branco, o que tiver mais contraste. Textos coloridos sobre fundo branco usam um tom escurecido até passar de 4,5:1. | F17 R1a · WCAG 2.2, 1.4.3 |

## 13. Publicação

| Código | Regra | Fonte |
|---|---|---|
| RN-070 | O ia.post tem agendador próprio, porque as redes não agendam pela API. Um post nunca é publicado duas vezes. | Requisitos não funcionais · decisão 10/12 |
| RN-071 | Redes do MVP: Instagram e LinkedIn. Substitui "só Instagram" (set/2026). | Decisão 10/12 |

---

## Fontes oficiais

- Meta, publicação de conteúdo e IG User Media: https://developers.facebook.com/docs/instagram-platform/content-publishing/
- WCAG 2.2: https://www.w3.org/TR/WCAG22/
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- Padrão de escrita das regras: SpecGuard, `references/regras-de-negocio.md`.
