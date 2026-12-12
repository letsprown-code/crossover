# ADR-001 · Tudo no Cloudflare

Data: 10/12/2026 (hospedagem) e 12/12/2026 (serviços) · Situação: Aceita · Quem decidiu: Letícia Santana

## Contexto
O ia.post precisa de telas, API, banco de dados, guarda de arquivos e um agendador que publique na hora marcada. É um MVP: custo baixo e pouca coisa para administrar.

## Decisão
Usar só serviços do Cloudflare:

| Necessidade | Serviço |
|---|---|
| Telas e API | Workers (com arquivos estáticos) |
| Banco de dados | D1 ([ADR-002](adr-002-banco-d1.md)) |
| Imagens e vídeos | R2 ([ADR-004](adr-004-arquivos-r2.md)) |
| Agendador | Cron Triggers + Queues ([ADR-003](adr-003-agendador.md)) |
| Segredos (chaves das redes) | Segredos do Worker |

## Por quê
- **Um fornecedor, uma conta, uma fatura.** Menos lugares para configurar e proteger.
- **Começa de graça.** Workers, D1, R2 e Queues têm plano grátis, que cobre o MVP e os testes ([preços dos Workers](https://developers.cloudflare.com/workers/platform/pricing/)).
- **Já é usado em outros projetos da Letícia** (ex.: Valen), então o caminho é conhecido.

## O que se perde
- Fica preso ao Cloudflare. Trocar depois dá trabalho, principalmente o banco (ver ADR-002).

## Quando rever
Se algum limite do plano grátis ou do D1 for atingido, ou se surgir um requisito que o Cloudflare não atende.
