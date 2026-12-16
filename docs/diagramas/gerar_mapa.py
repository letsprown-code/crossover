"""Gera o mapa de áreas do crossover a partir de mapa-areas.json.

Uso (na raiz do repositório):
    python3 docs/diagramas/gerar_mapa.py           # gera o SVG, a página e o bloco do README
    python3 docs/diagramas/gerar_mapa.py --checar  # só confere; sai com erro se algo estiver desatualizado

O que ele gera:
    docs/diagramas/mapa-areas.svg   imagem do mapa (vai no README)
    docs/diagramas/index.html       página interativa (menu, destaque, ampliar, baixar SVG)
    README.md                       o trecho entre <!-- mapa-areas:inicio --> e <!-- mapa-areas:fim -->

O que ele confere:
    1. Toda pasta de projeto na raiz (com README.md) está em mapa-areas.json.
    2. Todo link local de projeto aponta para um arquivo que existe.
    3. Todo projeto aparece em pelo menos uma área.
    4. O bloco do README e o SVG estão iguais ao que o JSON gera hoje.
"""
import datetime, html, json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
sys.path.insert(0, AQUI)
from c4kit import Diagrama, usar_paleta, pagina, P  # noqa: E402

usar_paleta('letscode')
from c4kit import P  # noqa: E402,F811  (P muda depois de usar_paleta)

INICIO = '<!-- mapa-areas:inicio (gerado por docs/diagramas/gerar_mapa.py: edite o mapa-areas.json, não este trecho) -->'
FIM = '<!-- mapa-areas:fim -->'
IGNORAR = {'docs', '.github'}

d_json = json.load(open(os.path.join(AQUI, 'mapa-areas.json'), encoding='utf-8'))
AREAS, PROJ = d_json['areas'], d_json['projetos']


# ---------------------------------------------------------------- conferência
def conferir():
    erros = []
    pastas = sorted(p for p in os.listdir(RAIZ)
                    if os.path.isdir(os.path.join(RAIZ, p)) and not p.startswith('.')
                    and p not in IGNORAR and os.path.exists(os.path.join(RAIZ, p, 'README.md')))
    for p in pastas:
        if p not in PROJ:
            erros.append(f'A pasta "{p}" não está em mapa-areas.json (projetos).')
    for pid, pj in PROJ.items():
        if not pj.get('externo') and not os.path.exists(os.path.join(RAIZ, pj['link'])):
            erros.append(f'O link de "{pid}" não existe: {pj["link"]}')
        if not any(pid in a['projetos'] for a in AREAS):
            erros.append(f'O projeto "{pid}" não está em nenhuma área.')
    for a in AREAS:
        for pid in a['projetos']:
            if pid not in PROJ:
                erros.append(f'A área "{a["titulo"]}" cita "{pid}", que não está em projetos.')
    return erros


# ---------------------------------------------------------------- desenho
def resumo():
    """Números contados do JSON (nada digitado à mão): projetos, áreas e situação."""
    sit = [pj['situacao'] for pj in PROJ.values() if not pj.get('externo')]
    areas = sum(1 for a in AREAS if not a.get('hipotese'))
    partes = [f'{len(PROJ)} projetos em {areas} áreas']
    concl = sum(s in ('Concluído', 'Versão pública') for s in sit)
    andam = sum(s == 'Em andamento' for s in sit)
    if concl: partes.append(f'{concl} concluídos')
    if andam: partes.append(f'{andam} em andamento')
    return ' · '.join(partes)


def desenhar():
    n = len(AREAS)
    W, M, G = 1240, 36, 22
    bw = (W - 2 * M - (n - 1) * G) / n
    linhas_max = max(2 + max(1, len(a['projetos'])) for a in AREAS)
    bh = 60 + linhas_max * 15 + 10
    y0 = 58
    yb = y0 + bh               # base das áreas
    yh = yb + 110              # topo da integração
    hh = 92
    yr = yh + hh + 70          # topo do resultado
    rh = 84
    yl = yr + rh + 34          # legenda
    H = yl + 62

    alt = ('Mapa de conceitos: ' + '; '.join(
        f'{a["titulo"]} {" ".join(a["verbo"])}' + (f' (projetos: {", ".join(PROJ[p]["nome"].replace(" ↗", "") for p in a["projetos"])})' if a['projetos'] else ' (sem projetos ainda)')
        for a in AREAS) + f'. Todas se cruzam na {d_json["integracao"]["titulo"].lower()}, que {d_json["resultado"]["verbo"]} {d_json["resultado"]["titulo"].lower()}.')
    d = Diagrama(W, H, alt)
    d.bruto(f'<text x="{M}" y="34" font-size="17" font-weight="700" fill="{P["texto"]}">{html.escape(d_json["titulo"])}</text>')

    for i, a in enumerate(AREAS):
        x = M + i * (bw + G)
        cx = x + bw / 2
        nomes = [PROJ[p]['nome'] for p in a['projetos']] or ['nenhum projeto ainda']
        linhas = [a['temas'], ''] + nomes
        d.caixa(x, y0, bw, bh, a['titulo'], 'Área', linhas, 'container', hipotese=a.get('hipotese', False))
        # fio fino entre os temas e os projetos (mesma conta de centralização do c4kit)
        ty = y0 + (bh - (50 + (len(linhas) - 1) * 15)) / 2 + 11
        d.bruto(f'<line x1="{cx-40}" y1="{ty+46}" x2="{cx+40}" y2="{ty+46}" stroke="{P["linha"]}" stroke-width="1"/>')
        v = a['verbo']
        d.seta([(cx, yb), (cx, yh)], v[0], cx, yb + 50, tracejada=a.get('hipotese', False),
               rotulo2=v[1] if len(v) > 1 else None)

    ig = d_json['integracao']
    d.caixa(M, yh, W - 2 * M, hh, ig['titulo'], ig['etiqueta'], [' · '.join(ig['linhas'] + [resumo()])], 'sistema')
    rs = d_json['resultado']
    rw = 440
    d.seta([(W / 2, yh + hh), (W / 2, yr)], rs['verbo'], W / 2 + 10, yh + hh + 39, 'start')
    d.caixa((W - rw) / 2, yr, rw, rh, rs['titulo'], rs['etiqueta'], [], 'externo')

    # legenda própria do mapa de conceitos
    itens = [(P['container'], 'Área de atuação', False), (P['sistema'], 'Integração (foco)', False),
             (P['externo'], 'Resultado', False)]
    if any(a.get('hipotese') for a in AREAS):
        itens.append((P['hipotese'], 'Hipótese [validar]', True))
    for i, ((f, b, _), nome, tr) in enumerate(itens):
        xx = M + i * 190
        da = ' stroke-dasharray="4 3"' if tr else ''
        d.bruto(f'<rect x="{xx}" y="{yl}" width="16" height="16" rx="4" fill="{f}" stroke="{b}" stroke-width="1.5"{da}/>'
                f'<text x="{xx+24}" y="{yl+13}" font-size="12.5" fill="{P["suave"]}">{nome}</text>')
    d.bruto(f'<text x="{M}" y="{yl+44}" font-size="11.5" fill="{P["suave"]}">Mapa de conceitos. Seta: o que a área entrega na integração. '
            f'↗ = repositório próprio. Gerado de docs/diagramas/mapa-areas.json.</text>')
    return d


# ---------------------------------------------------------------- README
def bloco_readme():
    ls = [INICIO, '',
          f'![Mapa de conceitos: {len(AREAS)} áreas de atuação se cruzam na {d_json["integracao"]["titulo"].lower()}, que {d_json["resultado"]["verbo"]} {d_json["resultado"]["titulo"].lower()}. A tabela abaixo descreve o mapa em palavras.](docs/diagramas/mapa-areas.svg)', '',
          '> **Versão interativa:** a [página do mapa de áreas (`docs/diagramas/index.html`)](docs/diagramas/index.html) tem destaque ao passar o mouse, zoom e download do SVG. No GitHub ela aparece como código: baixe o arquivo e abra no navegador.', '',
          '**O mapa em palavras:**', '',
          '| Área | Temas | O que entrega | Projetos que demonstram |',
          '| :--- | :--- | :--- | :--- |']
    for a in AREAS:
        projs = ', '.join(f'[{PROJ[p]["nome"].replace(" ↗", "")}]({PROJ[p]["link"]})' for p in a['projetos']) or 'Nenhum ainda'
        ls.append(f'| {a["titulo"]} | {a["temas"]} | {" ".join(a["verbo"])} | {projs} |')
    ig, rs = d_json['integracao'], d_json['resultado']
    ls += ['', f'Todas as áreas se cruzam na **{ig["titulo"].lower()}**, que {rs["verbo"]} **{rs["titulo"].lower()}**. Hoje são {resumo()}.', '', FIM]
    return '\n'.join(ls)


def readme_atualizado(texto):
    if INICIO not in texto or FIM not in texto:
        return None
    a, b = texto.index(INICIO), texto.index(FIM) + len(FIM)
    return texto[:a] + bloco_readme() + texto[b:]


# ---------------------------------------------------------------- principal
def main():
    checar = '--checar' in sys.argv
    erros = conferir()
    svg_novo = desenhar().svg()
    caminho_svg = os.path.join(AQUI, 'mapa-areas.svg')
    caminho_readme = os.path.join(RAIZ, 'README.md')
    readme = open(caminho_readme, encoding='utf-8').read()
    novo_readme = readme_atualizado(readme)
    if novo_readme is None:
        erros.append('O README.md não tem os marcadores do mapa de áreas.')

    if checar:
        if not os.path.exists(caminho_svg) or open(caminho_svg, encoding='utf-8').read() != svg_novo:
            erros.append('O mapa-areas.svg está desatualizado. Rode: python3 docs/diagramas/gerar_mapa.py')
        if novo_readme is not None and novo_readme != readme:
            erros.append('O bloco do mapa no README está desatualizado. Rode: python3 docs/diagramas/gerar_mapa.py')
        for e in erros:
            print('ERRO:', e)
        print('Mapa de áreas em dia.' if not erros else f'{len(erros)} pendência(s).')
        sys.exit(1 if erros else 0)

    for e in erros:
        print('AVISO:', e)
    desenhar().salvar(caminho_svg)
    if novo_readme is not None:
        open(caminho_readme, 'w', encoding='utf-8').write(novo_readme)
    hoje = datetime.date.today().strftime('%d/%m/%Y')
    pagina(os.path.join(AQUI, 'index.html'), 'Crossover · Como minhas áreas se conectam',
           [('mapa', 'Mapa de conceitos', 'Cada área de atuação, os projetos que a demonstram e o que ela faz pela integração.', 'mapa-areas.svg')],
           f'Portfólio da Letícia Santana. Gerado de mapa-areas.json em {hoje}.')
    print('Gerado: mapa-areas.svg, index.html' + (' e bloco do README.md' if novo_readme else ''))


if __name__ == '__main__':
    main()
