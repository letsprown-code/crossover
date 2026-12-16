# SpecGuard · exemplo de revisão

> Exemplo **fictício**, para mostrar o formato da saída e, principalmente, como o SpecGuard devolve o que falta em vez de inventar. Voltar para o [README do SpecGuard](README.md).

## Entrada

**Spec**

```markdown
# Recuperar senha

O usuário esquece a senha e precisa trocar. Enviar um link por e-mail para ele criar uma nova senha.

## Critérios de aceite
- Dado que pedi para recuperar a senha, quando abro o link, então consigo criar uma nova.
```

**Regras de negócio** (documento `regras-conta.md`, versão 1.2)

```markdown
- RN-10: o link de recuperação de senha vale por 30 minutos.
- RN-11: a senha tem pelo menos 10 caracteres.
```

## Saída (trechos)

**Veredito:** NÃO ESTÁ PRONTA

O objetivo é claro, já existe um critério de aceite no formato Dado/Quando/Então e há regras de negócio para comparar. Falta a spec seguir a validade do link e o tamanho da senha que as regras definem, e faltam os cenários de erro.

### Fontes lidas

| Fonte | Tipo | Data ou versão |
|---|---|---|
| Recuperar senha (texto colado) | Spec | não informada |
| regras-conta.md | Regras de negócio | versão 1.2 |

### Problemas (trecho)

| # | Severidade | Dimensão | Onde | Problema | Recomendação |
|---|---|---|---|---|---|
| P1 | ALTO | Aderência às regras | Spec (ausente) | A spec não cita a validade do link, que a RN-10 define. | Levar a RN-10 para a spec e para os critérios de aceite. |
| P2 | ALTO | Aderência às regras | Spec (ausente) | A spec não cita o tamanho mínimo da senha, que a RN-11 define. | Levar a RN-11 para a spec e para os critérios de aceite. |
| P3 | ALTO | Regras de negócio | regras-conta.md (ausente) | Não há regra para quantas vezes o link pode ser usado. | Definir nas regras de negócio quantas vezes o link pode ser usado. |

### Avisos de tema

| # | Tema | Onde na spec | Situação | Pergunta | Fonte |
|---|---|---|---|---|---|
| A1 | Dado pessoal | "Enviar um link por e-mail" | Não está nas regras nem na spec | Para que serve cada dado pessoal e qual é a base legal de cada tratamento? | LGPD, Art. 5, I; Art. 6, I e III; Art. 7 |

### Reescrita: o que falta preencher

**P1 · Requisitos**
- Antes: (não existe)
- Depois: "O link de recuperação vale por 30 minutos (RN-10). Link vencido mostra [preencher: mensagem de erro]."

**P3 · Regras de negócio**
- Antes: (não existe)
- Depois: "O link pode ser usado [preencher: quantas vezes]."

### Cenários BDD que faltam

```gherkin
Cenário: link vencido
  Dado que pedi a recuperação há 31 minutos (limite de 30 da RN-10, mais 1)
  Quando abro o link
  Então [preencher: o que o usuário vê e pode fazer]
```

## O que reparar

| Ponto | Por quê |
|---|---|
| Os 30 minutos e os 10 caracteres entram com o código da regra | Estão nas regras de negócio |
| O "link de uso único" não entra, mesmo sendo prática comum | Não está nas fontes. O SpecGuard pergunta "quantas vezes" e o time decide |
| O aviso de dado pessoal não muda a nota | Ele só pergunta e cita a lei |

> 💡 **Nota de estudo:** o `[preencher: ...]` é o que separa uma ferramenta de revisão de uma ferramenta que escreve a spec sozinha. A IA mostra **onde** falta; a decisão do **valor** fica com quem conhece o negócio.
