# ia.post · Design

Autoria: Letícia Santana, com apoio de IA · Data: 10/12/2026
Protótipos navegáveis, com dados de exemplo, abertos direto no navegador: [protótipo de Produção](https://letsprown-code.github.io/crossover/ia-post/design/prototipo-producao.html) e [protótipo de Aprovação](https://letsprown-code.github.io/crossover/ia-post/design/prototipo-aprovacao.html).

## Princípios

1. **Menos, porém melhor.** Uma ação principal por tela; o resto recolhido ("+", menu "⋯").
2. **Cor só onde tem significado.** Fundo branco, texto escuro, uma cor clara para destaque e uma escura para os botões. Selos e bolinhas de situação usam cor, sempre com palavra junto.
3. **Cada papel no seu espaço.** Produção e Aprovação não se misturam.
4. **Nada que pegue a pessoa de surpresa.** Prazo de aprovação visível na hora de criar; aviso claro quando um arquivo não serve; o cliente nunca recebe mensagem sem a pessoa revisar.
5. **Celular e computador sempre.** Toda tela testada em 390 px e em 1280/1440 px.

## Cores

Base: fundo `#FFFFFF`, texto `#15171C`, linhas `#ECECEF`, fundo suave `#F5F5F7`.

| Paleta | Destaque (claro) | Segunda cor | Botões | Situação |
|---|---|---|---|---|
| **Primavera** (padrão para quem não escolheu) | Lavanda `#D3D3FF` | Amarelo pastel `#FFEE8C` | `#575799` | Provisória **[validar]** |
| Frescor | Verde-menta `#ADEBB3` | Pêssego `#FFD3AC` | Verde-floresta `#2E6F40` | Opção |
| Costa | Azul-cadete `#5F9EA0` | Coral `#FF8559` | `#2F5E60` | Opção |
| Refinada | Azul-pastel `#B3EBF2` | Ouro suave `#F2CB91` | Carvão `#4A4A4A` | Opção |
| Calma | Lavanda `#D3D3FF` | Verde-menta `#ADEBB3` | `#575799` | Opção |
| Ensolarada | Açafrão `#F1C338` | Rosa-claro `#FFB5C0` | Marrom `#895129` | Opção |

**Por que essas:** todas saem das combinações que o próprio Figma recomenda nas páginas de cada cor (Lavanda, Azul-pastel, Açafrão, Verde-menta, Azul-cadete), e as combinações que o Figma diz que brigam ficaram de fora (ex.: lavanda com fúcsia, verde-limão ou azul-marinho).
**Contraste:** todos os botões passam de 4,5:1 sobre branco (entre 5,5 e 8,9). Cores claras nunca são usadas para texto.

**Aparência:** cada pessoa escolhe a paleta no menu do usuário (clicando no próprio nome), ou usa **Personalizar** com qualquer cor. A escolha é pessoal e fica salva. Na cor personalizada, o botão fica na cor escolhida e o texto vira preto ou branco, o que ler melhor; destaques usam a versão clara da cor e textos coloridos usam a versão escurecida até passar no contraste.

**Histórico da cor (não apagar):** começou com petróleo; a Letícia pediu Lavanda `#D3D3FF`; combinado com aço escuro `#2E5C87` (o Azul-aço `#4682B4` puro não passava no contraste: 4,1:1); depois "tinta + lavanda"; depois as paletas alegres; por fim, as seis do Figma, com Primavera provisória.

## Tipografia

- **Google Sans** em tudo (textos, títulos e números), escolhida pela Letícia.
- Caminho até ela: Instrument Sans (inicial) → testes com IBM Plex, slabs (Hepta, Epunda, Montagu, Zilla), fontes "de terminal" e seis estilos → a Letícia pediu opções do **site do Google Fonts** → catálogo oficial do Google Fonts (popularidade e tendência) → Google Sans.
- A Soho (Monotype) foi considerada, mas é paga e não está no Google Fonts.
- **Licença:** todas as fontes do Google Fonts são de código aberto e liberadas para uso comercial.
- **Privacidade:** no sistema real, hospedar a fonte no próprio servidor (Cloudflare), para o Google não receber o IP de quem usa **[validar]**.

## Layout

- **Menu lateral (gaveta)** que abre e fecha; com ele fechado, ícones com dica ao passar o mouse. No celular, menu embaixo e gaveta no "Mais".
- **Painel de produção:** tabela com filtro por rede e situação; visão em Colunas (Kanban).
- **Criar post:** duas colunas de campos, sem caixas em volta; prévia em painel cinza; barra de ações fixa embaixo.
- **Janelas (modais)** para: arquivo recusado, sinalizar impedimento, avisar o cliente, reagendar, cancelar.

## Benchmark e originalidade

Referência: mLabs ([benchmark-mlabs.md](../discovery/benchmark-mlabs.md)). Pegamos **padrões de tela** comuns no mercado (gaveta lateral, prévia ao lado, barra fixa, seções que abrem no "+"). **Não usamos** cores, textos, ícones, selos "NOVO", botões de IA nem a marca do mLabs. A tela tem funções próprias: um post por rede, prazo de aprovação, termômetro, impedimentos.
Não sou advogado: se houver dúvida séria, Brandeis ou advogado.

## Acessibilidade

- Contraste: 4,5:1 texto; 3:1 componentes (WCAG 2.2, 1.4.3 e 1.4.11).
- Cor nunca sozinha (1.4.1): toda bolinha de situação tem a palavra.
- Alvos de toque de 44 px; foco visível.

## Fontes
- Dieter Rams, dez princípios do bom design (Vitsœ): https://www.vitsoe.com/us/about/good-design
- Jony Ive (LoveFrom): https://www.lovefrom.com/jony
- Figma, significados das cores: https://www.figma.com/pt-br/cores/ (páginas Lavanda, Azul-pastel, Açafrão, Verde-menta, Azul-cadete)
- Google Fonts, FAQ: https://developers.google.com/fonts/faq
- Google Fonts, privacidade: https://developers.google.com/fonts/faq/privacy
- WCAG 2.2, contraste mínimo: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- WCAG 2.2, contraste de componentes: https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast
