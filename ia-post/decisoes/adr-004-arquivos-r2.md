# ADR-004 · Imagens e vídeos no R2

Data: 12/12/2026 · Situação: Aceita · Quem decidiu: Letícia Santana

## Contexto
A API do Instagram não recebe o arquivo direto: ela baixa a imagem ou o vídeo de um **link público** informado pelo sistema ([Meta, publicação de conteúdo](https://developers.facebook.com/docs/instagram-platform/content-publishing/)). Os arquivos também aparecem na prévia, para o Aprovador.

## Decisão
Guardar os arquivos no **R2**, o armazenamento de arquivos do Cloudflare.

## Por quê
- **Fica junto do resto** (ADR-001).
- **Sem cobrança de saída:** a Meta baixar o arquivo não gera custo extra ([preços do Cloudflare](https://www.cloudflare.com/plans/)).
- O arquivo só é guardado **depois** de passar pelas regras do formato (RN-026 a RN-030).

## O que falta decidir
- Se o link para a rede é um link público fixo ou um link temporário, que vale só durante a publicação. **[validar com quem for desenvolver]**

## Quando rever
Se o volume de vídeos passar do plano grátis.
