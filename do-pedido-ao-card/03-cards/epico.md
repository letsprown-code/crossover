# Etapa 3 · Épico e quebra em cards

> 📌 **Transparência:** cenário, empresa e datas simulados.

## Épico: Sistema de Remarcação de Passagens

**Resultado esperado:** o cliente da Viagens Ipê remarca sozinho os casos simples, vendo o valor antes de confirmar. Quando a companhia altera ou cancela o voo, ele escolhe o voo novo sem custo. Os casos que precisam de uma pessoa chegam ao atendimento com o motivo. Fontes: [conversa com o negócio](../01-negocio/conversa-com-o-negocio.md) e [regras de negócio](../02-regras/regras-de-negocio.md).

**Como saber que acabou:** os 8 cards abaixo foram entregues pelo agente e conferidos, com os critérios de aceite aprovados.

## Como a demanda foi quebrada

Cada card é uma **fatia vertical**: entrega um caminho completo, da tela à regra, que dá para abrir e conferir sozinho. Também cabe numa sessão do agente e diz quais cards precisam estar prontos antes dele ("bloqueado por").

Os cards C01 a C05 tratam o caso mais simples da remarcação voluntária: **um passageiro, só ida**. C06 e C07 ampliam para vários passageiros e para ida e volta. C08 trata a remarcação involuntária.

| Card | O que entrega para o cliente | Regras | Bloqueado por |
|---|---|---|---|
| C01 | Ver em "Minhas viagens" se cada pedido pode ser remarcado e, se não puder, por quê | RN-001, 002, 003, 019, 020, 025, 029 | Nenhum |
| C02 | Ser encaminhado ao atendimento com o motivo e um resumo pronto (M1 e M2) | RN-005, 018, 030 | C01 |
| C03 | Escolher uma nova data e ver os voos disponíveis (só ida) | RN-007, 009 | C01 |
| C04 | Ver taxa, diferença e total antes de confirmar | RN-010, 011, 012, 031 | C03 |
| C05 | Confirmar a remarcação e ver o pedido atualizado | RN-013, 014, 015, 016 | C04 |
| C06 | Remarcar pedido com mais de um passageiro | RN-008, 009, 010, 011, 032 | C05, C02 |
| C07 | Remarcar ida, volta ou as duas num pedido de ida e volta | RN-006 | C05 |
| C08 | Escolher o voo novo, sem custo, quando a companhia altera ou cancela o voo | RN-017, 021, 023, 025, 026, 027, 028, 033 | C01, C02 |

```mermaid
flowchart LR
  C01["C01 · Pode remarcar?"] --> C02["C02 · Encaminhar ao atendimento"]
  C01 --> C03["C03 · Escolher voo novo"]
  C03 --> C04["C04 · Ver valores"]
  C04 --> C05["C05 · Confirmar"]
  C05 --> C06["C06 · Vários passageiros"]
  C02 --> C06
  C05 --> C07["C07 · Ida e volta"]
  C01 --> C08["C08 · Voo alterado pela companhia"]
  C02 --> C08
```

*Leitura do diagrama: a seta sai do card que precisa estar pronto e chega ao card que depende dele. C01 não depende de nenhum. Depois do C01, C02 e C03 podem ser feitos em paralelo.*

## Padrões do protótipo

Valem para todas as subtarefas de todos os cards. Os cards apontam para cá e não repetem.

| # | Padrão |
|---|---|
| PP-1 | O protótipo fica em `prototipo/`: `index.html` (tela), `regras.js` (regras como funções, sem mexer na tela), `dados.js` (dados simulados) e `testes/regras.test.js`. |
| PP-2 | HTML, CSS e JavaScript puro, **sem framework, sem servidor e sem instalar pacotes**. Abrir `index.html` no navegador precisa bastar, e a mesma página funciona no GitHub Pages. |
| PP-3 | Nenhuma regra usa o relógio do computador: o "agora" vem de uma constante em `dados.js` (RN-019). |
| PP-4 | Toda regra tem teste automatizado em `testes/regras.test.js`, que roda com `node --test`. Se o Node não estiver instalado, o agente avisa e não instala nada sem pedir. |
| PP-5 | Acessibilidade: textos e botões são texto real, tudo funciona pelo teclado, e nenhuma informação depende só de cor. |
| PP-6 | Os dados são fictícios. A tela mostra o aviso "Protótipo com dados simulados". |
| PP-7 | O card só muda o que pede. Código de cards anteriores só é alterado quando o card diz qual parte muda. |

## Rastreabilidade: toda regra tem um card

| Regra | Card |
|---|---|
| RN-001, RN-002, RN-003, RN-019, RN-020, RN-029 | C01 |
| RN-005, RN-018, RN-030 | C02 (RN-018 reaproveitada em C06 e C08) |
| RN-007, RN-009 | C03 (RN-009 ampliada em C06) |
| RN-010, RN-011, RN-012, RN-031 | C04 (RN-010 a 012 ampliadas em C06) |
| RN-013, RN-014, RN-015, RN-016 | C05 |
| RN-008, RN-032 | C06 |
| RN-006 | C07 |
| RN-017, RN-021, RN-023, RN-025 a RN-028, RN-033 | C08 (RN-025 começa em C01, com o botão) |
| RNF-01 a RNF-03 | Todos os cards |
| RN-022 | Atendimento (a devolução não está no protótipo) |
| RN-024 | Dados: o pedido com alteração pequena já chega como Emitido |
| RN-004 | Removida |

> 💡 **Nota de estudo:** quebrar por **camada** ("fazer a tela", "fazer o cálculo") gera cards que ninguém consegue conferir sozinhos. Quebrar por **fatia vertical** gera cards que já mostram algo funcionando para o cliente.
