# SpecGuard · revisão de requisitos com IA

> Esta é a **versão pública** do SpecGuard: mostra o que ele faz, como funciona e onde já foi usado. As instruções completas, os scripts e os casos de teste ficam no repositório da ferramenta, que é privado.

Criei o SpecGuard para apoiar quem escreve especificações (specs) e ajudar a deixá-las corretas e completas antes de chegarem ao time de desenvolvimento.

Ele compara a spec com as regras de negócio da empresa, aponta o que falta com o trecho exato e diz se a história está pronta para o time. Serve para qualquer produto, porque não traz regra de negócio pronta: as regras vêm da empresa. E **nunca inventa dado**: o que falta volta como `[preencher: ...]`, para quem escreve completar.

Funciona em qualquer IA: como *Agent Skill* (formato aberto de pacote de instruções para IA) ou como um arquivo único de instruções.

---

## De aplicativo que usa IA a produto IA First

| | v1 · maio de 2026 | v2 · dezembro de 2026 |
|---|---|---|
| Onde roda | Aplicativo em Python que chamava a API do Claude | Em qualquer IA, sem instalar nada nem ter chave de API |
| Regras de negócio | Fixas, dentro do projeto | Vêm da empresa: anexo, pasta do Drive, repositório do GitHub ou a própria spec |
| Contas | A nota vinha do modelo | Scripts refazem a nota e procuram invenção |
| LGPD e segurança | Entravam na nota | Viram avisos com fonte oficial, que não mexem na nota |
| Riscos | Catálogo fixo | Todo aviso vira risco mapeado: aberto, tratado ou aceito |
| Conferência | Uma análise | Outro agente confere a saída: quem fez não confere |
| Testes | Dois exemplos | Seis casos fictícios, testados por funcionalidade |

A v1 nasceu como projeto da certificação em Arquitetura de Soluções com IA (Ibmec).

---

## Como funciona

```mermaid
flowchart TD
  A(["Início: spec + regras de negócio"]) --> B["Lista as fontes lidas, com data ou versão"]
  B --> C["Confere as regras: cobrem a spec, dão para testar, não se contradizem"]
  C --> D["Confere a escrita: completude, clareza, coerência e se o time consegue começar"]
  D --> E["Compara a spec com as regras, e só com elas"]
  E --> F["Avisa os temas que as regras não cobrem, com a fonte oficial"]
  F --> G["Dá a nota, conta a prontidão e mapeia os riscos"]
  G --> H[["Scripts refazem a nota e procuram invenção"]]
  H --> I{"Nota ≥ 75, nenhum CRÍTICO<br/>e prontidão ≥ 80%?"}
  I -->|"Sim"| J(["Fim: pronta para o time"])
  I -->|"Não"| K[/"Devolve o que falta como [preencher] e os cenários BDD que faltam"/]
  K --> L(["Fim: quem escreve completa e revisa de novo"])
```

*Leitura do fluxo: o SpecGuard lê a spec e as regras, confere as duas, avisa os temas sem resposta e dá o veredito. Se não está pronta, devolve o que falta sem inventar valor.*

### Nota em 6 dimensões

| Dimensão | Peso | O que mede |
|---|---|---|
| Completude | 20 | A spec tem as partes que precisa |
| Clareza | 15 | Cada frase tem uma só leitura |
| Coerência | 15 | A spec não se contradiz |
| Compreensibilidade técnica | 15 | O time consegue começar só com o que está escrito |
| Regras de negócio | 15 | As regras cobrem a spec e dão para testar |
| Aderência às regras | 20 | A spec segue o que as regras dizem |

Cada problema tem uma severidade (CRÍTICO, ALTO, MÉDIO ou BAIXO) e desconta em uma dimensão só.

### Prontidão em 10 itens (*Definition of Ready*)

Objetivo · escopo com "fora do escopo" · dono · usuários · fluxo principal · erros e casos de borda · requisitos não funcionais com número · regras com código e testáveis · critérios de aceite em Dado/Quando/Então · spec segue as regras.

### Avisos de tema, com fonte oficial

Quando a spec toca um assunto que as regras não cobrem, o SpecGuard **pergunta**, cita a fonte e não dá a resposta. O aviso não mexe na nota: o time decide.

| Assunto | Fonte oficial |
|---|---|
| Dado pessoal, dado sensível, criança, guarda, direitos do titular, envio a outra empresa, incidente | LGPD (Lei 13.709/2018) e Enunciado CD/ANPD nº 1/2023 |
| Controle de acesso, validação de entrada, dado em log, registro de operação crítica | OWASP ASVS 5.0.0 e OWASP Logging Cheat Sheet |
| Serviço externo, desempenho e disponibilidade | ISO/IEC 25010:2023 |
| Acessibilidade | WCAG 2.2 (W3C) |
| Cartão de pagamento | PCI DSS v4.0.1 |

> 💡 **Nota de estudo:** separar **problema** de **aviso** evita que a ferramenta "decida" pelo time. Problema é o que a spec ou as regras dizem errado ou deixam de dizer. Aviso é uma pergunta que só o time, o jurídico ou o encarregado de dados responde.

---

## Resultados dos testes

Seis casos fictícios: cadastro, pagamentos, lembretes com dado de saúde de crianças, cupom com regras contraditórias, exportação de relatório e convite sem regras. O teste confere se a ferramenta **funciona** como as regras dela dizem, sem resultado esperado fixo.

Última rodada (08/12/2026): **108 de 110 checagens (98%)**, sem nenhum valor inventado.

---

## Onde é usado

| Case | O que o SpecGuard fez |
|---|---|
| [Do pedido ao card](../do-pedido-ao-card/04-specguard/README.md) | Revisou os 8 cards escritos para um agente de código, em três rodadas, até todos chegarem a nota 100 |
| [ia.post](../ia-post/revisoes/README.md) | As regras de negócio seguem o padrão do SpecGuard; a revisão das specs F01 a F17 é a próxima etapa |

Um exemplo completo de entrada e saída, com um caso fictício, está em [exemplo de revisão do SpecGuard](exemplo.md).

---

## Aviso

O SpecGuard aponta perguntas e cita fontes oficiais. Ele não dá parecer jurídico: as decisões de LGPD e de segurança são do time, com o jurídico ou o encarregado de dados.

Feito pela **Letícia Santana**, com apoio de agentes de IA sob revisão humana.
