"""Diagramas do case "Do pedido ao card" no padrão C4 da Letícia.

Gera em ../diagramas/: contexto (C4 nível 1), fluxo em raias da remarcação
(com os gatilhos) e o ciclo do projeto, mais a página interativa.
Uso: python3 diagramas.py
Cenário, empresa e dados simulados.
"""
import os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c4kit
from c4kit import Diagrama, usar_paleta, pagina

# Paleta pastel do case: os cinzas da Let's Code com um azul-céu pastel como única cor de destaque.
PASTEL = dict(c4kit.PALETAS['letscode'])
PASTEL.update({
    'sistema': ('#D6E8F7', '#8DB4D6', '#0D0D0D'),
    'destaque': ('#D6E8F7', '#8DB4D6', '#0D0D0D'),
    'hipotese_sistema': ('#EEF5FC', '#8DB4D6', '#0D0D0D'),
})
usar_paleta(PASTEL)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'diagramas')
e = html.escape


def passo_hipotese(d, x, y, w, titulo, sub=None):
    """Etapa ainda não decidida: borda tracejada e cor de hipótese."""
    f, b, t = c4kit.P['hipotese']
    g = [f'<g class="el" data-id="{d._id()}"><title>{e(titulo)} [hipótese]</title>',
         f'<rect x="{x}" y="{y}" width="{w}" height="58" rx="12" fill="{f}" stroke="{b}" stroke-width="2" stroke-dasharray="7 5"/>',
         f'<text x="{x+w/2}" y="{y+25}" text-anchor="middle" fill="{t}" font-size="13" font-weight="700">{e(titulo)}</text>']
    if sub:
        g.append(f'<text x="{x+w/2}" y="{y+42}" text-anchor="middle" fill="{t}" font-size="11">{e(sub)}</text>')
    g.append('</g>')
    d.bruto(''.join(g))


# ---------------------------------------------------------------------------
# Nível 1 · Contexto
# ---------------------------------------------------------------------------
d = Diagrama(1200, 590, 'Contexto: o cliente consulta e remarca em Minhas viagens; o sistema troca informações com a companhia aérea e com o pagamento e encaminha as exceções ao atendimento, que resolve com o cliente.')
d.caixa(60, 60, 240, 110, 'Cliente', 'Pessoa', ['consulta e remarca', 'as próprias viagens'], 'pessoa')
d.caixa(900, 60, 240, 110, 'Atendimento', 'Pessoa', ['resolve as exceções,', 'reembolso e crédito'], 'pessoa')
d.caixa(450, 250, 300, 140, 'Minhas viagens · remarcação', 'Sistema', ['elegibilidade, voos novos,', 'valores e confirmação'], 'sistema')
d.caixa(60, 400, 240, 110, 'Companhia aérea', 'Sistema externo', ['voos disponíveis,', 'alterações e cancelamentos'], 'externo')
d.caixa(900, 400, 240, 110, 'Pagamento', 'Sistema externo', ['cobra taxa e diferença', '(simulado no protótipo)'], 'externo')
d.seta([(180, 170), (180, 220), (520, 220), (520, 250)], 'consulta e remarca', 330, 212)
d.seta([(680, 250), (680, 220), (1020, 220), (1020, 170)], 'encaminha com o motivo', 860, 212)
d.seta([(900, 100), (300, 100)], 'resolve o caso', 600, 92)
d.seta([(450, 330), (360, 330), (360, 430), (300, 430)], 'pede a troca', 400, 322)
d.seta([(300, 480), (520, 480), (520, 390)], 'informa voos e alterações', 410, 472)
d.seta([(750, 360), (820, 360), (820, 455), (900, 455)], 'cobra', 860, 447)
d.legenda(60, 555, ('pessoa', 'sistema', 'externo'))
d.salvar(f'{OUT}/n1-contexto.svg')

# ---------------------------------------------------------------------------
# Fluxo dinâmico em raias: a remarcação, com os gatilhos
# ---------------------------------------------------------------------------
d = Diagrama(1520, 1130, 'Fluxo da remarcação em raias. Dois gatilhos: o cliente quer remarcar, ou a companhia altera ou cancela o voo. Na voluntária, o sistema confere a tarifa e o prazo de 48 horas, o cliente escolhe a data, vê os valores e confirma. Na involuntária, com 48 horas ou mais, o cliente aceita o voo proposto ou escolhe outro, sem custo; para receber o valor, vai ao atendimento; com menos de 48 horas, fala direto com a companhia.')
d.raias([(0, 300, 'Cliente'), (300, 690, 'Minhas viagens (autosserviço)'), (990, 260, 'Atendimento'), (1250, 270, 'Companhia aérea')])

# gatilhos
d.inicio_fim(150, 60, 230, 'Gatilho: quer remarcar')
d.inicio_fim(1385, 60, 240, 'Gatilho: altera ou cancela')

# entrada
d.passo(320, 52, 220, '1 · Abre "Minhas viagens"', 'lista os pedidos')
d.seta([(265, 80), (320, 80)], 'abre', 292, 72)
d.decisao(430, 190, 'Companhia alterou o voo?', 112)
d.seta([(430, 110), (430, 158)])

# involuntária
d.decisao(680, 190, '48 h ou mais?', 75)
d.seta([(542, 190), (605, 190)], 'sim', 573, 182)
d.inicio_fim(680, 280, 200, 'Fim: fala com a companhia')
d.seta([(680, 222), (680, 280)], 'não · M7', 688, 256, 'start')
d.passo(1275, 140, 220, 'C · Envia alternativas', 'voo proposto e outros')
d.seta([(1385, 100), (1385, 140)])
d.passo(790, 161, 195, 'I1 · Mostra as opções', 'voo proposto ou outro')
d.seta([(755, 190), (790, 190)], 'sim', 772, 182)
d.seta([(1275, 169), (985, 169)], 'envia as opções', 1130, 161)
d.decisao(887, 290, 'Troca de voo?', 95)
d.seta([(887, 219), (887, 258)])
d.passo(790, 360, 195, 'I2 · Confirma sem custo', 'não pode ser desfeita')
d.seta([(887, 322), (887, 360)], 'sim', 895, 345, 'start')
d.inicio_fim(887, 450, 190, 'Fim: voo trocado')
d.seta([(887, 418), (887, 450)])
d.passo(1010, 261, 220, 'A · Reembolso ou crédito', 'motivo M5 ou M6', 'pessoa')
d.seta([(982, 290), (1010, 290)], 'não', 996, 282)
d.inicio_fim(1120, 360, 210, 'Fim: valor devolvido')
d.seta([(1120, 319), (1120, 360)])

# voluntária
d.decisao(430, 400, 'Tarifa Promocional?', 105)
d.seta([(430, 222), (430, 368)], 'não', 440, 300, 'start')
d.inicio_fim(150, 380, 240, 'Fim: tarifa não permite')
d.seta([(325, 400), (270, 400)], 'sim', 297, 392)
d.decisao(430, 520, '48 h ou mais?', 95)
d.seta([(430, 432), (430, 488)], 'não', 440, 465, 'start')
d.passo(1010, 491, 220, 'B · Atende o caso', 'motivo M1: menos de 48 h', 'pessoa')
d.seta([(525, 520), (1010, 520)], 'não', 760, 512)
d.inicio_fim(1120, 590, 230, 'Fim: atendimento resolve')
d.seta([(1120, 549), (1120, 590)])
d.passo(40, 590, 220, '2 · Escolhe a nova data', 'mesma origem e destino')
d.seta([(430, 552), (430, 619), (260, 619)], 'sim', 440, 578, 'start')
d.passo(320, 680, 220, '3 · Lista voos com lugar', 'até o fim da validade')
d.seta([(150, 648), (150, 709), (320, 709)], 'nova data', 235, 701)
d.passo(320, 770, 220, '4 · Calcula os valores', 'taxa + diferença = total')
d.seta([(430, 738), (430, 770)])
d.passo(40, 860, 220, '5 · Aceita e confirma', 'política de remarcação')
d.seta([(430, 828), (430, 889), (260, 889)], 'mostra o resumo', 345, 881)
d.decisao(430, 970, 'Voo ainda tem lugar?', 100)
d.seta([(150, 918), (150, 970), (330, 970)], 'confirma', 240, 962)
d.seta([(530, 970), (590, 970), (590, 709), (540, 709)], 'não · lotou', 597, 850, 'start')
d.passo(320, 1040, 220, '6 · Cobra e atualiza', 'mantém o localizador')
d.seta([(430, 1002), (430, 1040)], 'sim', 440, 1025, 'start')
d.inicio_fim(150, 1049, 230, 'Fim: viagem remarcada')
d.seta([(320, 1069), (265, 1069)])
d.salvar(f'{OUT}/fluxo-remarcacao.svg')

# ---------------------------------------------------------------------------
# Ciclo do projeto: do pedido ao card
# ---------------------------------------------------------------------------
d = Diagrama(1250, 700, 'Ciclo do projeto em raias: o negócio faz o pedido; a analista levanta as regras e escreve o card; o SpecGuard revisa; o card vai para o Jira; o Claude Code implementa; a analista confere e, se houver desvio, escreve o card v2.')
d.raias([(0, 230, 'Negócio'), (230, 270, 'Analista'), (500, 230, 'SpecGuard'), (730, 250, 'Jira'), (980, 270, 'Claude Code')])
d.inicio_fim(115, 60, 190, 'Pedido do negócio')
d.passo(255, 52, 220, '1 · Conversa e regras', 'necessidade, RN, exceções', 'pessoa')
d.seta([(210, 80), (255, 80)])
d.passo(255, 140, 220, '2 · Escreve o card', 'história + subtarefas', 'pessoa')
d.seta([(365, 110), (365, 140)])
d.passo(505, 140, 220, '3 · Revisa o card', 'nota e prontidão')
d.seta([(475, 169), (505, 169)])
d.decisao(615, 260, 'Pronto e aprovado?', 100)
d.seta([(615, 198), (615, 228)])
d.seta([(515, 260), (365, 260), (365, 198)], 'não · ajustar', 440, 252)
d.passo(745, 320, 220, '4 · Cria no Jira', 'épico, história, subtarefas')
d.seta([(615, 292), (615, 349), (745, 349)], 'sim', 680, 341)
d.passo(1005, 320, 220, '5 · Implementa', 'uma subtarefa por vez')
d.seta([(965, 349), (1005, 349)])
d.passo(255, 440, 220, '6 · Confere a entrega', 'eixos Card e Padrões', 'pessoa')
d.seta([(1115, 378), (1115, 469), (475, 469)], 'entrega', 800, 461)
d.decisao(365, 560, 'Atende o card?', 95)
d.seta([(365, 498), (365, 528)])
d.passo(745, 531, 220, '7 · Card v2 no Jira', 'desvio registrado')
d.seta([(460, 560), (745, 560)], 'não · desvio', 600, 552)
d.seta([(965, 560), (1235, 560), (1235, 335), (1225, 335)], 'reabre', 1100, 552)
d.inicio_fim(115, 620, 200, 'Fim: entregue')
d.seta([(365, 592), (365, 640), (215, 640)], 'sim', 375, 612, 'start')
d.salvar(f'{OUT}/ciclo-do-projeto.svg')

pagina(f'{OUT}/index.html', 'Do pedido ao card · diagramas', [
    ('ciclo', 'Ciclo do projeto', 'Do pedido do negócio ao card v2: quem faz cada passo.', 'ciclo-do-projeto.svg'),
    ('contexto', 'Nível 1 · Contexto', 'Quem usa a remarcação e com quem ela conversa.', 'n1-contexto.svg'),
    ('fluxo', 'Fluxo da remarcação', 'Os dois gatilhos e os caminhos da remarcação voluntária e da involuntária.', 'fluxo-remarcacao.svg'),
], 'Viagens Ipê é uma agência fictícia. Cenário e dados simulados.')
print('Gerado em', os.path.abspath(OUT))
