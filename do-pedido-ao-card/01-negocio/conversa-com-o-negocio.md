# Etapa 1 · Conversa com o negócio

> 📌 **Transparência:** a empresa (Viagens Ipê), as pessoas, os números e as datas desta conversa são **simulados** para demonstração. Nenhum dado real faz parte deste case.

| Item | Valor |
|---|---|
| Data | 16/12/2026 (data simulada) |
| Quem pediu | Marina Couto, coordenadora de Atendimento (personagem fictícia) |
| Quem conduziu | Letícia Santana, Analista de Requisitos |
| Duração | 40 minutos (simulada) |

---

## 1. O pedido, do jeito que chegou

> "Quero um botão de remarcar na área do cliente."

Um pedido assim descreve uma **solução**. Antes de aceitar a solução, a conversa procura o **problema**.

## 2. A conversa

| # | Pergunta da analista | Resposta do negócio |
|---|---|---|
| 1 | O que acontece hoje quando o cliente quer remarcar? | Ele chama o chat. A pessoa do atendimento confere a tarifa, procura um voo novo, calcula a taxa e a diferença e faz a troca no sistema da companhia. |
| 2 | Quanto isso pesa no atendimento? | Remarcação é cerca de 4 em cada 10 conversas do chat. Cada uma leva uns 20 minutos. *(números simulados)* |
| 3 | O que dá errado com mais frequência? | Cálculo errado de taxa e diferença. E cliente que espera na fila para ouvir "sua tarifa não permite remarcar". |
| 4 | Todo pedido de remarcação é simples? | Não. Mudar origem ou destino, remarcar só um passageiro, voo cancelado pela companhia e embarque muito perto precisam de uma pessoa olhando. |
| 5 | Então o botão resolve tudo? | Não. Resolve os casos simples. Os outros precisam chegar ao atendimento já com o motivo. |
| 6 | O que a política da Viagens Ipê diz sobre prazo, taxa e diferença? | Está no documento de política de remarcação. *(As regras viraram o mapa da etapa 2.)* |
| 7 | Como você vai saber que deu certo? | Menos conversas de remarcação simples no chat e nenhum erro de cálculo. |
| 8 | E quando quem muda o voo é a companhia? | É outra coisa: a remarcação involuntária. O cliente não paga nada, e a companhia tem que oferecer uma opção que atenda. Hoje a companhia mostra o voo proposto e outras opções, e o cliente só confirma. Mas quem compra pela agência é atendido pela agência. |
| 9 | Até quando o cliente consegue resolver pela agência? | Até 48 horas antes do embarque. A agência precisa desse prazo de segurança, porque falar com a companhia pode levar tempo, por telefone ou chat. Em cima da hora, o cliente fala direto com a companhia. |
| 10 | Existe limite de remarcações? | Não. Na voluntária, o cliente pode remarcar quantas vezes quiser, pagando a taxa da tarifa. A tarifa promocional não remarca. |
| 11 | Se o voo novo for mais barato, a diferença volta? | Não. A companhia normalmente não diz isso, então a tela precisa avisar antes de confirmar. |

## 3. A necessidade real

| Visão | Texto |
|---|---|
| Pedido inicial | "Um botão de remarcar na área do cliente." |
| **Problema** | O atendimento gasta tempo com remarcações simples e erra cálculos. O cliente espera para descobrir o que podia ver sozinho. |
| **Necessidade** | O cliente remarca sozinho os casos simples, vendo o valor antes de confirmar. Quando a companhia muda o voo, ele escolhe o voo novo sem custo. Os casos que precisam de uma pessoa chegam ao atendimento com o motivo já identificado. |
| **Como medir** | Conversas de remarcação simples no chat e erros de cálculo de taxa e diferença. *(metas numéricas: [validar] com o negócio)* |

```mermaid
flowchart LR
  A(["Início: Cliente quer remarcar"]) --> B{"Caso simples?"}
  B -->|"Sim"| C["Remarca sozinho<br/>e vê o valor antes"]
  B -->|"Não"| D[/"Atendimento recebe<br/>o pedido com o motivo"/]
  C --> E(["Fim: Viagem remarcada"])
  D --> E
```

> 💡 **Nota de estudo:** as perguntas 8 a 11 mudaram três regras do primeiro rascunho: o prazo passou de 24 para 48 horas, o limite de remarcações saiu, e a remarcação involuntária ganhou um caminho próprio. Era o que o agente teria programado errado.

> 💡 **Nota de estudo:** a pergunta 5 é a mais importante. Ela separa o que o produto resolve sozinho do que continua com uma pessoa. Sem ela, o card nasce "remarcar qualquer pedido", e o agente programa o caso impossível.

## 4. O que fica para depois

- Pagamento real e integração com a companhia aérea (no protótipo, os dois são simulados).
- Remarcação pelo aplicativo.
- Metas numéricas de sucesso ([validar]).
