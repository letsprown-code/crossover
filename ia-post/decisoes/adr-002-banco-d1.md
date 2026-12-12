# ADR-002 · Banco D1 no MVP, com isolamento por conta no código

Data: 12/12/2026 · Situação: Aceita · Quem decidiu: Letícia Santana

## Contexto
O ia.post é multiempresa: cada conta (agência, autônomo ou empresa) só pode ver os próprios dados. Havia duas opções:

| Opção | Prós | Contras |
|---|---|---|
| **D1** (SQL do Cloudflare) | Mesmo lugar que o resto; plano grátis; sem servidor para cuidar | Não tem isolamento por linha (RLS) no próprio banco |
| **PostgreSQL** de outro fornecedor, ligado pelo Hyperdrive | Tem isolamento por linha (RLS) | Mais um fornecedor, mais uma conta e mais custo |

## Decisão
Usar o **D1** no MVP. O isolamento entre contas fica no código.

## Por quê
- **Cabe no plano grátis:** 5 milhões de linhas lidas e 100 mil linhas escritas por dia, 5 GB no total ([Cloudflare, D1 e preços](https://blog.cloudflare.com/making-full-stack-easier-d1-ga-hyperdrive-queues/)). Sobra para o MVP.
- **Tudo num lugar só** (ADR-001).
- **O risco tem controle claro**, descrito abaixo.

## Como o isolamento é garantido
1. Toda tabela de dados de cliente tem a coluna `conta_id`.
2. Toda consulta passa por uma única camada de acesso ao banco, que sempre acrescenta o filtro da conta da pessoa logada. Nenhuma rota escreve SQL solto.
3. **Teste obrigatório:** para cada rota, um teste tenta ler e alterar dado de outra conta e precisa falhar. Sem esse teste passando, nada vai para produção.

## O que se perde
- Um erro no código pode expor dado de outra conta, coisa que o RLS do PostgreSQL bloquearia no próprio banco. Os itens 2 e 3 acima existem para isso.

## Quando rever
Se o ia.post crescer para muitos clientes, ou se um cliente exigir isolamento no banco, migrar para PostgreSQL com RLS. O Hyperdrive liga o PostgreSQL ao Worker sem mudar o resto da arquitetura.
