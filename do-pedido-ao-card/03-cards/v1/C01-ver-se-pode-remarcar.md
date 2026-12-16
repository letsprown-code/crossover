# C01 · Ver em "Minhas viagens" se o pedido pode ser remarcado

| Versão | Dona | Situação | Bloqueado por | SpecGuard |
|---|---|---|---|---|
| v1 | Letícia Santana (Analista de Requisitos) | Rascunho para aprovação | Nenhum | Pronta · 100 · 10 de 10 (rodada 2) |

> 📌 Cenário, empresa, pessoas e datas **simulados**.

## Contexto

Hoje o cliente da Viagens Ipê chama o chat para descobrir se pode remarcar, e muitas vezes ouve que não pode. Este é o primeiro card do épico "Sistema de Remarcação de Passagens": ele cria a área "Minhas viagens" do protótipo e diz, para cada pedido, se a remarcação pelo autosserviço é possível. Fontes: [conversa com o negócio](../../01-negocio/conversa-com-o-negocio.md), [regras de negócio](../../02-regras/regras-de-negocio.md) e [dados de teste](../dados-de-teste.md).

## Objetivo

O cliente abre "Minhas viagens" e vê a lista dos seus pedidos. Em cada um, vê o botão "Remarcar", o botão "Ver opções" (quando a companhia alterou ou cancelou o voo) **ou** o motivo por que não pode seguir por ali.

## Regras

| Código | Resumo |
|---|---|
| RN-001 | Só pedido Emitido pode ser remarcado. Em outra situação, sem botão e com a situação na tela. Exceção: Alterado e Cancelado pela companhia seguem a seção 5 das regras. |
| RN-002 | Com 48 horas ou mais até o embarque, pode. Com menos, motivo M1. |
| RN-003 | Tarifa Promocional: "Sua tarifa não permite remarcação". |
| RN-025 | Alterado ou cancelado pela companhia, com 48 horas ou mais: botão "Ver opções". |
| RN-029 | Alterado ou cancelado pela companhia, com menos de 48 horas: motivo M7. |
| RN-019 | Horário de Brasília. Agora simulado: 15/01/2027, 10:00. |
| RN-020 | Mais de um impedimento: vale o primeiro da ordem situação → passageiro com bilhete cancelado → tarifa → prazo. |

Textos dos motivos M1 e M7: tabela "Motivos" das regras de negócio. Textos do pedido alterado ou cancelado: seção "Situações de um pedido".

## Requisitos não funcionais

| Código | Meta |
|---|---|
| RNF-01 | Desempenho: cada tela aparece em até 1 segundo com os dados de teste, depois do clique. |
| RNF-02 | Segurança: 0 envios de dados para fora da página, nada gravado no navegador, só dados fictícios. |
| RNF-03 | Acessibilidade: WCAG 2.2, nível AA. |

## Critérios de aceite

```gherkin
# language: pt
Funcionalidade: Ver se o pedido pode ser remarcado

  Contexto:
    Dado que o agora simulado é 15/01/2027 às 10:00
    E que o cliente abriu "Minhas viagens"

  Cenário: Pedido que pode ser remarcado
    Dado o pedido ABC123, Emitido, tarifa Clássica, embarque em 20/01/2027 às 08:00, nenhuma remarcação
    Então o pedido ABC123 mostra o botão "Remarcar"

  Cenário: Borda: exatamente 48 horas antes do embarque
    Dado o pedido BCD234, Emitido, tarifa Flex, embarque em 17/01/2027 às 10:00, nenhuma remarcação
    Então o pedido BCD234 mostra o botão "Remarcar"

  Cenário: Borda: um minuto a menos que 48 horas
    Dado o pedido CDE345, Emitido, tarifa Clássica, embarque em 17/01/2027 às 09:59, nenhuma remarcação
    Então o pedido CDE345 não mostra o botão "Remarcar"
    E mostra "Faltam menos de 48 horas para o embarque."

  Cenário: Tarifa Promocional
    Dado o pedido DEF456, Emitido, tarifa Promocional, embarque em 25/01/2027 às 14:00, nenhuma remarcação
    Então o pedido DEF456 não mostra o botão "Remarcar"
    E mostra "Sua tarifa não permite remarcação"

  Cenário: Voo alterado pela companhia
    Dado o pedido FGH678, Alterado pela companhia, tarifa Clássica, voo atual JC 1005 com embarque em 30/01/2027 às 21:00
    Então o pedido FGH678 não mostra o botão "Remarcar"
    E mostra "Seu voo foi alterado pela companhia."
    E mostra o botão "Ver opções"

  Cenário: Voo cancelado pela companhia
    Dado o pedido IJK901, Cancelado pela companhia, tarifa Flex, embarque em 05/02/2027 às 09:00
    Então o pedido IJK901 não mostra o botão "Remarcar"
    E mostra "Seu voo foi cancelado pela companhia."
    E mostra o botão "Ver opções"

  Cenário: Voo alterado pela companhia, com menos de 48 horas
    Dado o pedido JKL012, Alterado pela companhia, tarifa Clássica, embarque em 16/01/2027 às 20:00
    Então o pedido JKL012 não mostra o botão "Ver opções"
    E mostra "Faltam menos de 48 horas para o embarque. Fale direto com a companhia aérea."

  Cenário: Pedido cancelado
    Dado o pedido GHI789, Cancelado, tarifa Clássica, embarque em 02/02/2027 às 11:00
    Então o pedido GHI789 não mostra o botão "Remarcar"
    E mostra a situação "Cancelado"

  Cenário: Dois impedimentos ao mesmo tempo
    Dado o pedido HIJ890, Emitido, tarifa Promocional, embarque em 15/01/2027 às 18:00, nenhuma remarcação
    Então o pedido HIJ890 mostra só "Sua tarifa não permite remarcação"
    E não mostra "Faltam menos de 48 horas para o embarque."
```

Todos os pedidos acima têm **um passageiro** e **só ida**.

## Fora do escopo

- O que acontece ao clicar em "Remarcar" (C03) e em "Ver opções" (C08). Neste card, os botões existem, mas ainda não abrem nada.
- O botão "Falar com o atendimento" e o resumo para o atendimento (C02).
- Pedidos com mais de um passageiro (C06) e de ida e volta (C07).
- Login, cadastro e qualquer dado real de cliente.

## Dependências

- **Bloqueado por:** nenhum. Este é o primeiro card.
- **Já existe:** nada. Este card cria a pasta do protótipo.
- **Dados:** os 9 pedidos marcados "C01" em [dados de teste](../dados-de-teste.md), com nomes de passageiro fictícios.

## Tarefas por frente

Cada linha vira uma subtarefa, filha desta história. Valem os Padrões do protótipo do [épico](../epico.md) (PP-1 a PP-7).

| Subtarefa | Quem pega |
|---|---|
| [Dados] Criar `dados.js` com o agora simulado (15/01/2027, 10:00) e os 9 pedidos dos cenários | Agente |
| [Regras] Criar em `regras.js` a função que diz se o pedido pode ser remarcado ou qual é o motivo (RN-001, 002, 003, 020, 025, 029), com um teste por cenário | Agente |
| [Tela] Criar em `index.html` a lista "Minhas viagens", com o botão "Remarcar", o botão "Ver opções" ou o motivo em cada pedido | Agente |
| [Conferência] Conferir os eixos Card e Padrões e registrar os desvios | Analista |

## Definição de pronto

- [ ] As 4 subtarefas concluídas
- [ ] Os 9 cenários conferidos na tela
- [ ] `node --test` sem falhas
- [ ] Desvios, se houver, registrados na tabela "card × entrega × desvio"

---

# Subtarefas de C01

Cada bloco abaixo vira um card do tipo subtarefa, filho da história C01. O texto do bloco é a descrição da subtarefa.

## [Dados] Criar os dados simulados
**O que fazer:** criar `dados.js` com o agora simulado (15/01/2027, 10:00) e os 9 pedidos dos cenários, com nomes de passageiro fictícios.
**Regras:** RN-019
**Cenários que ela prova:** dá a base de todos os cenários de C01
**Padrões:** PP-1, PP-3, PP-6
**Pronto quando:** os 9 localizadores dos cenários existem em `dados.js`, com os mesmos valores da história.

## [Regras] Criar a regra "pode remarcar?"
**O que fazer:** criar em `regras.js` a função que recebe um pedido e o agora e devolve "pode remarcar" ou o motivo, com um teste por cenário.
**Regras:** RN-001, RN-002, RN-003, RN-020, RN-025, RN-029
**Cenários que ela prova:** os 9 cenários de C01
**Padrões:** PP-1, PP-3, PP-4
**Pronto quando:** `node --test` roda 9 testes, todos passando.

## [Tela] Criar "Minhas viagens"
**O que fazer:** criar em `index.html` a lista de pedidos, com o botão "Remarcar", o botão "Ver opções" ou o texto do motivo em cada um, usando a função de `regras.js`.
**Regras:** RN-001, RN-003, RN-019 e os textos dos motivos M1 e M7 e do pedido alterado ou cancelado
**Cenários que ela prova:** os 9 cenários de C01, na tela
**Padrões:** PP-1, PP-2, PP-5, PP-6
**Pronto quando:** abrir `index.html` mostra os 9 pedidos, e o botão recebe foco pelo teclado.

## [Conferência] Conferir a entrega de C01
**Eixo Card:**
1. Abrir `prototipo/index.html` e, para cada cenário, achar o pedido pelo localizador e comparar com o "Então".
2. Rodar `node --test` na pasta `prototipo` e ver todos os testes passarem.

**Eixo Padrões:**
1. Conferir PP-1 e PP-2: só os arquivos combinados e nenhum pacote instalado.
2. Conferir PP-3: nenhuma regra usa o relógio do computador.
3. Conferir PP-5: navegar pela lista só com o teclado.

**Pronto quando:** cada cenário e cada padrão tem "passou" ou um desvio registrado na tabela "card × entrega × desvio".
