# ADR-005 · App próprio do ia.post na Meta

Data: 11/12/2026 e 12/12/2026 · Situação: Aceita · Quem decidiu: Letícia Santana

## Contexto
Para publicar no Instagram, o sistema precisa de um app na Meta for Developers com o caso de uso de Instagram. A empresa já tinha um app de WhatsApp. Havia duas opções: aproveitar esse app ou criar um novo.

## Decisão
Criar um **app próprio, "ia.post"**, ligado ao portfólio da empresa na Meta.

## Por quê
- **O app de WhatsApp não aceita mais nenhum caso de uso.** A Meta não oferece o caso de uso de Instagram para ele.
- **Uma revisão não atrapalha a outra.** Cada app passa pela revisão da Meta com as próprias permissões.
- **Chaves separadas.** Se uma chave vazar, só um app é afetado.
- **A verificação da empresa já vale.** O portfólio já é verificado, e a Meta exige isso para o acesso avançado ([Meta, visão geral da plataforma do Instagram](https://developers.facebook.com/documentation/instagram-platform/overview)).
- **É o mesmo padrão do LinkedIn,** em que a API de gestão de páginas precisa ser o único produto do app ([LinkedIn, guia de suporte para parceiros](https://learn.microsoft.com/en-us/linkedin/shared/linkedin-api-partner-support-guide)).

## Situação em 12/12/2026
- App criado, em modo de desenvolvimento, e ligado ao portfólio da empresa.
- Falta: caso de uso de Instagram, política de privacidade, e-mail de contato confirmado e, com o sistema funcionando, a revisão da Meta.

## O que se perde
- Mais um app para manter. É pouco trabalho.
