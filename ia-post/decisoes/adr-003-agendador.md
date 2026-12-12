# ADR-003 · Agendador próprio: Cron Trigger + Queues

Data: 10/12/2026 (agendador próprio) e 12/12/2026 (como) · Situação: Aceita · Quem decidiu: Letícia Santana

## Contexto
Aprovar um post já agenda (RN-034). Mas as APIs do Instagram e do LinkedIn só publicam na hora da chamada, sem agendamento. O ia.post precisa chamar a rede na hora marcada, sem perder post e **sem publicar duas vezes** (RN-070).

## Decisão
- **Cron Trigger** a cada minuto: procura no banco os posts "Aprovado e agendado" cuja hora chegou e põe cada um numa **fila (Queues)**.
- **Publicador** (Worker que lê a fila): chama a API da rede, tenta de novo se falhar e registra o resultado.

## Por quê
- **A fila entrega com garantia e tenta de novo sozinha.** Se a rede falhar por um instante, o post não se perde.
- **Separa "achar o post" de "publicar".** Um post lento não atrasa os outros.
- **Queues está no plano grátis desde fevereiro de 2026**, com 10 mil operações por dia ([Cloudflare, Queues no plano grátis](https://developers.cloudflare.com/changelog/2026-02-04-queues-free-plan/)).

## Como evitar publicar duas vezes
A fila pode entregar a mesma mensagem mais de uma vez. Por isso, antes de chamar a rede, o publicador muda o post de "Aprovado e agendado" para "publicando" numa operação única no banco. Se o post já não estava "Aprovado e agendado", ele para ali. O id que a rede devolve fica guardado no post.

## O que se perde
- Precisão de até 1 minuto na hora da publicação.
- No plano grátis, a mensagem fica no máximo 24 horas na fila. Basta, porque o post é publicado em minutos.

## Quando rever
Se a precisão de 1 minuto não bastar, ou se o volume passar do plano grátis.
