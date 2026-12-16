"""c4kit: kit para desenhar diagramas C4 em SVG e montar a página interativa.

Use junto com o SKILL.md desta pasta. Só precisa de Python 3 (sem dependências).
Opcional: com o pacote cairosvg instalado, salva também uma prévia em PNG.

Exemplo mínimo:

    from c4kit import Diagrama, usar_paleta, pagina
    usar_paleta('letscode')
    d = Diagrama(1200, 510, 'Texto alternativo do diagrama')
    d.caixa(60, 50, 230, 110, 'Cliente', 'Pessoa', ['quem usa'], 'pessoa')
    d.caixa(450, 290, 300, 140, 'Sistema X', 'Sistema', ['o que faz'], 'sistema')
    d.seta([(240, 160), (450, 330)], 'usa', 330, 230)
    d.legenda(60, 470)
    d.salvar('saida/n1-contexto.svg')
    pagina('saida/index.html', 'Arquitetura do Sistema X',
           [('n1-contexto', 'Nível 1 · Contexto', 'Quem usa e com quem conversa.', 'n1-contexto.svg')])
"""
import html, os

e = html.escape

# ---------------------------------------------------------------------------
# PALETAS. Para um projeto novo, crie uma entrada aqui com as cores do projeto.
# Cada tipo tem: (fundo, borda, texto). Use contraste mínimo de 4,5:1 no texto.
# ---------------------------------------------------------------------------
PALETAS = {
    # Let's Code Design System (usada no SkySpell)
    'letscode': {
        'texto': '#0D0D0D', 'linha': '#8A8A8A', 'suave': '#5E5E5E',
        'raia0': '#F5F5F5', 'raia1': '#FFFFFF', 'fundo': '#FFFFFF',
        'fonte': "Inter,system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif",
        'pessoa': ('#5E5E5E', '#5E5E5E', '#FFFFFF'),
        'sistema': ('#DFFF00', '#A0B300', '#0D0D0D'),
        'container': ('#FFFFFF', '#8A8A8A', '#0D0D0D'),
        'componente': ('#FFFFFF', '#C7C7C7', '#0D0D0D'),
        'externo': ('#F5F5F5', '#D6D6D6', '#0D0D0D'),
        'registro': ('#F5F5F5', '#D6D6D6', '#0D0D0D'),
        'hipotese_sistema': ('#F7FFBF', '#A0B300', '#0D0D0D'),
        'hipotese': ('#FFFFFF', '#8A8A8A', '#0D0D0D'),
        'destaque': ('#DFFF00', '#A0B300', '#0D0D0D'),
    },
    # Cores clássicas dos exemplos do modelo C4 (c4model.com)
    'c4-classico': {
        'texto': '#1d2128', 'linha': '#5d6470', 'suave': '#5d6470',
        'raia0': '#f1efe9', 'raia1': '#f7f5f0', 'fundo': '#FFFFFF',
        'fonte': "system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif",
        'pessoa': ('#08427b', '#08427b', '#FFFFFF'),
        'sistema': ('#1168bd', '#1168bd', '#FFFFFF'),
        'container': ('#438dd5', '#438dd5', '#FFFFFF'),
        'componente': ('#85bbf0', '#85bbf0', '#0b2440'),
        'externo': ('#666b73', '#666b73', '#FFFFFF'),
        'registro': ('#85bbf0', '#85bbf0', '#0b2440'),
        'hipotese_sistema': ('#FFFFFF', '#1168bd', '#1168bd'),
        'hipotese': ('#FFFFFF', '#666b73', '#1d2128'),
        'destaque': ('#fff4d6', '#b38600', '#4d3800'),
    },
}
P = dict(PALETAS['letscode'])


def usar_paleta(nome_ou_dict):
    """Escolhe a paleta: um nome de PALETAS ou um dicionário com as mesmas chaves."""
    global P
    P = dict(PALETAS[nome_ou_dict]) if isinstance(nome_ou_dict, str) else dict(nome_ou_dict)


ROTULOS = {'pessoa': 'Pessoa', 'sistema': 'Sistema em foco', 'container': 'Container',
           'componente': 'Componente', 'externo': 'Sistema externo'}


class Diagrama:
    """Um diagrama SVG: caixas C4, setas com rótulo, fronteira, raias e legenda.

    Cada caixa e cada seta fica num <g class="el"> com data-id, para a página
    interativa destacar o elemento sob o mouse.
    """

    def __init__(s, w, h, alt):
        s.w, s.h, s.alt = w, h, alt
        s.o = [f'<rect width="{w}" height="{h}" fill="{P["fundo"]}"/>']
        s.n = 0

    def _id(s):
        s.n += 1
        return f'e{s.n}'

    def caixa(s, x, y, w, h, titulo, etiqueta, linhas, tipo, hipotese=False):
        """tipo: pessoa, sistema, container, componente, externo.
        hipotese=True: borda tracejada e cor mais clara (ainda não decidido)."""
        cx = x + w / 2
        g = [f'<g class="el" data-id="{s._id()}"><title>{e(titulo)} [{e(etiqueta)}]</title>']
        if hipotese:
            f, b, t = P['hipotese_sistema'] if tipo == 'sistema' else P['hipotese']
            g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{f}" stroke="{b}" stroke-width="2" stroke-dasharray="7 5"/>')
        else:
            f, b, t = P[tipo]
            if tipo == 'pessoa':
                g.append(f'<circle cx="{cx}" cy="{y-2}" r="16" fill="{f}"/>')
            g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{f}" stroke="{b}" stroke-width="1.5"/>')
        # texto centralizado na altura da caixa
        bloco = 50 + (len(linhas) - 1) * 15 if linhas else 30
        ty = y + (h - bloco) / 2 + 11
        g.append(f'<text x="{cx}" y="{ty}" text-anchor="middle" fill="{t}" font-size="14" font-weight="700">{e(titulo)}</text>')
        g.append(f'<text x="{cx}" y="{ty+16}" text-anchor="middle" fill="{t}" font-size="11" opacity=".85">[{e(etiqueta)}]</text>')
        for i, l in enumerate(linhas):
            g.append(f'<text x="{cx}" y="{ty+36+i*15}" text-anchor="middle" fill="{t}" font-size="11.5">{e(l)}</text>')
        g.append('</g>')
        s.o.append(''.join(g))

    def seta(s, pontos, rotulo=None, lx=None, ly=None, ancora='middle', tracejada=False, rotulo2=None):
        """pontos: lista de (x, y). O rótulo fica em (lx, ly), com um halo branco por trás."""
        p = ' '.join(f'{a},{b}' for a, b in pontos)
        da = ' stroke-dasharray="6 4"' if tracejada else ''
        g = [f'<g class="el" data-id="{s._id()}">']
        if rotulo:
            g.append(f'<title>{e(rotulo)}{(" " + e(rotulo2)) if rotulo2 else ""}</title>')
        g.append(f'<polyline points="{p}" fill="none" stroke="{P["linha"]}" stroke-width="1.5"{da} marker-end="url(#ah)"/>')
        if rotulo:
            g.append(s._rot(lx, ly, rotulo, ancora))
            if rotulo2:
                g.append(s._rot(lx, ly + 14, rotulo2, ancora))
        g.append('</g>')
        s.o.append(''.join(g))

    def _rot(s, x, y, t, ancora='middle'):
        # halo em dois textos: funciona em qualquer visualizador (não depende de paint-order)
        return (f'<text x="{x}" y="{y}" text-anchor="{ancora}" font-size="11.5" fill="{P["fundo"]}" stroke="{P["fundo"]}" stroke-width="5" stroke-linejoin="round">{e(t)}</text>'
                f'<text x="{x}" y="{y}" text-anchor="{ancora}" font-size="11.5" fill="{P["texto"]}">{e(t)}</text>')

    def rotulo(s, x, y, t, ancora='middle'):
        s.o.append(s._rot(x, y, t, ancora))

    def fronteira(s, x, y, w, h, nome):
        """Moldura tracejada do sistema (no nível 2) ou do container (no nível 3)."""
        s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="none" stroke="{P["linha"]}" stroke-width="1.4" stroke-dasharray="8 5"/>'
                   f'<text x="{x+14}" y="{y+h-14}" fill="{P["texto"]}" font-size="13" font-weight="700">{e(nome)}</text>')

    def legenda(s, x, y, tipos=('pessoa', 'sistema', 'container', 'externo')):
        """Legenda das cores dentro do diagrama (o modelo C4 pede uma em cada diagrama)."""
        for i, t in enumerate(tipos):
            f, b, _ = P[t]
            xx = x + i * 170
            s.o.append(f'<rect x="{xx}" y="{y}" width="16" height="16" rx="4" fill="{f}" stroke="{b}" stroke-width="1.5"/>'
                       f'<text x="{xx+24}" y="{y+13}" font-size="12.5" fill="{P["suave"]}">{ROTULOS[t]}</text>')

    # ----- fluxo dinâmico em raias -----
    def raias(s, raias, altura_titulo=40):
        """raias: lista de (x, largura, nome). Alterna os dois tons de fundo."""
        for i, (x, w, n) in enumerate(raias):
            c = P['raia0'] if i % 2 == 0 else P['raia1']
            s.o.append(f'<rect x="{x}" y="0" width="{w}" height="{s.h}" fill="{c}"/>'
                       f'<text x="{x+w/2}" y="26" text-anchor="middle" fill="{P["texto"]}" font-size="14" font-weight="700">{e(n)}</text>'
                       f'<line x1="{x}" y1="{altura_titulo}" x2="{x+w}" y2="{altura_titulo}" stroke="{P["texto"]}" opacity=".35"/>')

    def passo(s, x, y, w, titulo, sub=None, tipo='container'):
        """Etapa do fluxo (altura fixa de 58). Numere o título: '1 · Entrevista'."""
        f, b, t = P[tipo]
        g = [f'<g class="el" data-id="{s._id()}"><title>{e(titulo)}</title>',
             f'<rect x="{x}" y="{y}" width="{w}" height="58" rx="12" fill="{f}" stroke="{b}" stroke-width="1.5"/>']
        if sub:
            g.append(f'<text x="{x+w/2}" y="{y+25}" text-anchor="middle" fill="{t}" font-size="13" font-weight="700">{e(titulo)}</text>'
                     f'<text x="{x+w/2}" y="{y+42}" text-anchor="middle" fill="{t}" font-size="11">{e(sub)}</text>')
        else:
            g.append(f'<text x="{x+w/2}" y="{y+34}" text-anchor="middle" fill="{t}" font-size="13" font-weight="700">{e(titulo)}</text>')
        g.append('</g>')
        s.o.append(''.join(g))

    def inicio_fim(s, cx, y, w, t):
        """Pílula de início ou de fim do fluxo."""
        s.o.append(f'<g class="el" data-id="{s._id()}"><rect x="{cx-w/2}" y="{y}" width="{w}" height="40" rx="20" fill="{P["fundo"]}" stroke="{P["linha"]}" stroke-width="1.6"/>'
                   f'<text x="{cx}" y="{y+25}" text-anchor="middle" fill="{P["texto"]}" font-size="13" font-weight="700">{e(t)}</text></g>')

    def decisao(s, cx, cy, t, meia_largura=92):
        """Losango de decisão. As saídas são setas com rótulo (sim, não, ajustar...)."""
        hw = meia_largura
        s.o.append(f'<g class="el" data-id="{s._id()}"><polygon points="{cx},{cy-32} {cx+hw},{cy} {cx},{cy+32} {cx-hw},{cy}" fill="{P["fundo"]}" stroke="{P["linha"]}" stroke-width="1.6"/>'
                   f'<text x="{cx}" y="{cy+4}" text-anchor="middle" fill="{P["texto"]}" font-size="12.5" font-weight="700">{e(t)}</text></g>')

    def bruto(s, t):
        s.o.append(t)

    def svg(s):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{e(s.alt)}" font-family="{P["fonte"]}">'
                f'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{P["linha"]}"/></marker></defs>'
                + ''.join(s.o) + '</svg>')

    def salvar(s, caminho, previa_png=True):
        os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
        t = s.svg()
        open(caminho, 'w', encoding='utf-8').write(t)
        if previa_png:
            try:
                import cairosvg
                cairosvg.svg2png(bytestring=t.encode(), write_to=caminho[:-4] + '.png', output_width=int(s.w * 1.4))
            except ImportError:
                pass
        return caminho


# ---------------------------------------------------------------------------
# PÁGINA INTERATIVA: um HTML só, sem dependências, com os SVGs embutidos.
# ---------------------------------------------------------------------------
def pagina(caminho, titulo, itens, introducao=''):
    """itens: lista de (id, titulo, descricao, arquivo_svg) na ordem de leitura.
    Os arquivos SVG são lidos da mesma pasta do HTML e embutidos na página."""
    base = os.path.dirname(os.path.abspath(caminho))
    secoes, nav = [], []
    for i, (sid, t, desc, arq) in enumerate(itens):
        svg = open(os.path.join(base, arq), encoding='utf-8').read()
        svg = svg.replace('id="ah"', f'id="ah{i}"').replace('url(#ah)', f'url(#ah{i})')
        nav.append(f'<a href="#{e(sid)}">{e(t)}</a>')
        secoes.append(
            f'<section id="{e(sid)}"><div class="cab"><h2>{e(t)}</h2>'
            f'<div class="acoes"><button type="button" class="zoom" aria-pressed="false">Ampliar</button>'
            f'<a class="baixar" href="{e(arq)}" download>Baixar SVG</a></div></div>'
            f'<p>{e(desc)}</p><div class="quadro">{svg}</div></section>')
    pg = f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<style>
:root{{--fg:{P["texto"]};--suave:{P["suave"]};--linha:#E5E5E5;--fundo:#FFFFFF;--fundo2:#F5F5F5;--destaque:{P["destaque"][0]};--destaque-borda:{P["destaque"][1]}}}
@media (prefers-color-scheme:dark){{:root{{--fg:#F5F5F5;--suave:#C7C7C7;--linha:#333;--fundo:#141414;--fundo2:#1E1E1E}}}}
*{{box-sizing:border-box}}body{{margin:0;font-family:{P["fonte"]};color:var(--fg);background:var(--fundo);line-height:1.5}}
header{{padding:32px 24px 8px;max-width:1240px;margin:auto}}h1{{margin:0 0 6px;font-size:28px}}header p{{margin:0;color:var(--suave)}}
nav{{position:sticky;top:0;z-index:2;background:var(--fundo);border-bottom:1px solid var(--linha);padding:10px 24px;display:flex;gap:8px;flex-wrap:wrap;justify-content:center}}
nav a{{color:var(--fg);text-decoration:none;font-size:14px;padding:6px 12px;border-radius:999px;border:1px solid var(--linha)}}
nav a:hover,nav a:focus-visible{{background:var(--destaque);border-color:var(--destaque-borda);color:#0D0D0D}}
main{{max-width:1240px;margin:auto;padding:8px 24px 48px}}section{{padding-top:28px;scroll-margin-top:56px}}
.cab{{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}}h2{{margin:0;font-size:20px}}
section>p{{color:var(--suave);margin:4px 0 12px}}.acoes{{display:flex;gap:8px}}
.acoes button,.acoes a{{font:inherit;font-size:13px;color:var(--fg);background:var(--fundo2);border:1px solid var(--linha);border-radius:8px;padding:6px 12px;cursor:pointer;text-decoration:none}}
.quadro{{background:#FFFFFF;border:1px solid var(--linha);border-radius:16px;padding:12px;overflow:auto}}
.quadro svg{{display:block;width:100%;height:auto}}.quadro.ampliado svg{{width:auto;max-width:none}}
.quadro svg:hover .el{{opacity:.3;transition:opacity .15s}}.quadro svg .el:hover{{opacity:1}}
@media (prefers-reduced-motion:reduce){{.quadro svg:hover .el{{transition:none}}}}
footer{{text-align:center;color:var(--suave);font-size:13px;padding:24px}}
</style></head><body>
<header><h1>{e(titulo)}</h1><p>{e(introducao)}</p></header>
<nav aria-label="Diagramas">{''.join(nav)}</nav>
<main>{''.join(secoes)}</main>
<footer>Passe o mouse (ou toque) numa caixa ou seta para destacá-la. "Ampliar" mostra o diagrama no tamanho real.</footer>
<script>
document.querySelectorAll('.zoom').forEach(function(b){{b.addEventListener('click',function(){{
var q=b.closest('section').querySelector('.quadro');var on=q.classList.toggle('ampliado');
b.setAttribute('aria-pressed',on);b.textContent=on?'Ajustar à tela':'Ampliar';}});}});
</script></body></html>'''
    open(caminho, 'w', encoding='utf-8').write(pg)
    return caminho
