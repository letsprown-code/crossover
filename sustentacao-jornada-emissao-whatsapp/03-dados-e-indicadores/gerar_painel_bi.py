"""Gera os ativos visuais de BI a partir de base-incidentes-emissao.csv:
1. imagens/painel-resumo-bi.svg -> espelhado nativamente nos Markdowns do GitHub
2. painel-interativo.html -> dashboard interativo completo (filtros estilo Power BI, roda em qualquer navegador / GitHub Pages sem precisar instalar Power BI Desktop)
"""
import csv
import datetime
import json
from collections import Counter, defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "base-incidentes-emissao.csv"
IMG_DIR = BASE_DIR / "imagens"
IMG_DIR.mkdir(parents=True, exist_ok=True)
SVG_PATH = IMG_DIR / "painel-resumo-bi.svg"
HTML_PATH = BASE_DIR / "painel-interativo.html"

SLA_META_MIN = {"P1": 60, "P2": 120, "P3": 240, "P4": 480}

records = []
with CSV_PATH.open(encoding="utf-8") as f:
    for r in csv.DictReader(f):
        t1 = datetime.datetime.strptime(r["data_abertura"], "%Y-%m-%d %H:%M:%S")
        t2 = datetime.datetime.strptime(r["data_resolucao"], "%Y-%m-%d %H:%M:%S")
        dur_min = round((t2 - t1).total_seconds() / 60.0, 1)
        records.append({
            "id_chamado": r["id_chamado"],
            "id_pedido": r["id_pedido"],
            "data_abertura": r["data_abertura"],
            "dia": r["data_abertura"][8:10] + "/11",
            "data_iso": r["data_abertura"][:10],
            "data_resolucao": r["data_resolucao"],
            "duracao_min": dur_min,
            "horas_ate_embarque": int(r["horas_ate_embarque"]),
            "severidade": r["severidade"],
            "etapa_falha": r["etapa_falha"],
            "codigo_erro_api": r["codigo_erro_api"],
            "status_whatsapp": r["status_whatsapp"],
            "time_responsavel": r["time_responsavel"],
            "sla_atingido": r["sla_atingido"],
        })

total = len(records)
sla_sim = sum(1 for r in records if r["sla_atingido"] == "Sim")
sla_pct = round(sla_sim * 100.0 / total, 2)
mttr_h = round(sum(r["duracao_min"] for r in records) / total / 60.0, 2)
limbo_pos = sum(
    1 for r in records
    if r["etapa_falha"] == "Disparo_WhatsApp" and r["status_whatsapp"] == "Nao_Disparado"
)
nao_disp_total = sum(1 for r in records if r["status_whatsapp"] == "Nao_Disparado")
falha_wpp_pct = round(
    sum(1 for r in records if r["status_whatsapp"] in ("Failed", "Nao_Disparado")) * 100.0 / total, 2
)

# Severity breakdown
sev_stats = []
for sev in ("P1", "P2", "P3", "P4"):
    sub = [r for r in records if r["severidade"] == sev]
    qtd = len(sub)
    sim = sum(1 for r in sub if r["sla_atingido"] == "Sim")
    pct = round(sim * 100.0 / qtd, 2)
    m_h = round(sum(r["duracao_min"] for r in sub) / qtd / 60.0, 2)
    sev_stats.append((sev, qtd, m_h, SLA_META_MIN[sev] / 60.0, pct, sim, qtd - sim))

# Error ranking
err_counts = Counter(r["codigo_erro_api"] for r in records).most_common()

# Daily volume for sparkline/bar chart
daily_counts = defaultdict(lambda: {"ok": 0, "estouro": 0})
for r in records:
    if r["sla_atingido"] == "Sim":
        daily_counts[r["dia"]]["ok"] += 1
    else:
        daily_counts[r["dia"]]["estouro"] += 1
sorted_days = sorted(daily_counts.keys(), key=lambda d: int(d[:2]))

# 1) Generate clean Tufte-style SVG Dashboard for native GitHub Markdown rendering
svg_parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" width="960" height="540" role="img" aria-labelledby="title desc">',
    '  <title id="title">Painel de Indicadores — Sustentação da Jornada WhatsApp (Nov/2026)</title>',
    '  <desc id="desc">Resumo de 30 incidentes: SLA Compliance 80,00%, MTTR 2,61h, 6 pedidos no limbo pós-emissão em 18/11 e recuperação comprovada em 23/11.</desc>',
    '  <rect width="960" height="540" rx="14" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>',
    '  <!-- Header -->',
    '  <rect x="0" y="0" width="960" height="58" rx="14" fill="#0f172a"/>',
    '  <rect x="0" y="40" width="960" height="18" fill="#0f172a"/>',
    '  <text x="24" y="27" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-size="16" font-weight="700">Painel Executivo &amp; Operacional — Sustentação WhatsApp (Pós-Compra Aéreo)</text>',
    '  <text x="24" y="46" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="12">Fonte: base-incidentes-emissao.csv (30 chamados simulados · Nov/2026) · Estilo Edward Tufte (comparação direta contra meta)</text>',
]

# 4 KPI Cards
cards = [
    ("TOTAL DE INCIDENTES", f"{total}", "INC-2026-001 a 030", "#1e293b", "#e2e8f0"),
    ("COMPLIANCE DE SLA", f"{sla_pct:.2f}%".replace(".", ","), "Meta >= 95% (24 Sim / 6 Nao)", "#b91c1c", "#fecaca"),
    ("MTTR GERAL (RESOLUÇÃO)", f"{mttr_h:.2f} h".replace(".", ","), "Média: 156,5 minutos", "#1d4ed8", "#bfdbfe"),
    ("LIMBO PÓS-EMISSÃO (401)", f"{limbo_pos} pedidos", f"De {nao_disp_total} Nao_Disparado totais", "#b45309", "#fde68a"),
]
for idx, (label, val, sub, accent, border_col) in enumerate(cards):
    x = 24 + idx * 230
    svg_parts.append(f'  <rect x="{x}" y="74" width="214" height="86" rx="10" fill="#ffffff" stroke="{border_col}" stroke-width="1.5"/>')
    svg_parts.append(f'  <rect x="{x}" y="74" width="6" height="86" rx="3" fill="{accent}"/>')
    svg_parts.append(f'  <text x="{x+18}" y="96" fill="#64748b" font-family="system-ui, sans-serif" font-size="11" font-weight="700">{label}</text>')
    svg_parts.append(f'  <text x="{x+18}" y="128" fill="{accent}" font-family="system-ui, sans-serif" font-size="26" font-weight="800">{val}</text>')
    svg_parts.append(f'  <text x="{x+18}" y="148" fill="#475569" font-family="system-ui, sans-serif" font-size="12">{sub}</text>')

# Left Panel: SLA & MTTR by Severity
svg_parts.append('  <rect x="24" y="176" width="450" height="172" rx="10" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>')
svg_parts.append('  <text x="40" y="200" fill="#0f172a" font-family="system-ui, sans-serif" font-size="13" font-weight="700">Cumprimento de SLA e MTTR por Severidade (Janela de Voo)</text>')
svg_parts.append('  <line x1="342" y1="212" x2="342" y2="332" stroke="#0f172a" stroke-dasharray="3,3" stroke-width="1"/>')
svg_parts.append('  <text x="346" y="220" fill="#0f172a" font-family="system-ui, sans-serif" font-size="11" font-weight="600">Meta 95%</text>')

janela_lbl = {"P1": "<=6h", "P2": "7-24h", "P3": "25-72h", "P4": ">72h"}
for i, (sev, qtd, m_h, meta_h, pct, sim, nao) in enumerate(sev_stats):
    y = 228 + i * 28
    bar_w = int(pct * 2.0)  # 100% = 200px, start at x=152 -> 95% = 152 + 190 = 342
    col = "#dc2626" if pct < 80 else "#2563eb"
    svg_parts.append(f'  <text x="40" y="{y+13}" fill="#1e293b" font-family="system-ui, sans-serif" font-size="12" font-weight="700">{sev} ({janela_lbl[sev]})</text>')
    svg_parts.append(f'  <rect x="152" y="{y}" width="200" height="16" rx="4" fill="#f1f5f9"/>')
    svg_parts.append(f'  <rect x="152" y="{y}" width="{bar_w}" height="16" rx="4" fill="{col}"/>')
    pct_str = f"{pct:.1f}%".replace(".", ",")
    mh_str = f"{m_h:.2f}h".replace(".", ",")
    svg_parts.append(f'  <text x="362" y="{y+13}" fill="#334155" font-family="system-ui, sans-serif" font-size="12">{pct_str} · MTTR {mh_str}</text>')

# Right Panel: Error Code Ranking
svg_parts.append('  <rect x="490" y="176" width="446" height="172" rx="10" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>')
svg_parts.append('  <text x="506" y="200" fill="#0f172a" font-family="system-ui, sans-serif" font-size="13" font-weight="700">Ranking por Código Técnico (codigo_erro_api)</text>')

short_err = {
    "WEBHOOK_401_UNAUTHORIZED": "WEBHOOK_401 (Limbo)",
    "NONE": "NONE (Fila / Pagamento)",
    "HTTP_504_TIMEOUT": "HTTP_504_TIMEOUT",
    "WPP_131026_UNDELIVERABLE": "WPP_131026 (Failed)",
    "ERR_CIA_AEREA_TARIFA": "ERR_CIA_AEREA_TARIFA",
}
for i, (code, cnt) in enumerate(err_counts):
    y = 220 + i * 24
    bw = int((cnt / 8.0) * 150)
    col = "#dc2626" if "401" in code else ("#d97706" if "504" in code or "TARIFA" in code else "#475569")
    pct_e = f"{cnt * 100.0 / total:.1f}%".replace(".", ",")
    svg_parts.append(f'  <text x="506" y="{y+12}" fill="#1e293b" font-family="monospace" font-size="11.5">{short_err[code]}</text>')
    svg_parts.append(f'  <rect x="692" y="{y}" width="{bw}" height="14" rx="3" fill="{col}"/>')
    svg_parts.append(f'  <text x="{698 + bw}" y="{y+12}" fill="#0f172a" font-family="system-ui, sans-serif" font-size="12" font-weight="700">{cnt} ({pct_e})</text>')

# Bottom Full-Width Panel: Daily Timeline highlighting 18/11 Outage & 23/11 Post-RCA Verification
svg_parts.append('  <rect x="24" y="362" width="912" height="158" rx="10" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>')
svg_parts.append('  <text x="40" y="386" fill="#0f172a" font-family="system-ui, sans-serif" font-size="13" font-weight="700">Linha do Tempo de Incidentes em Novembro/2026 (Marcação de Eventos Operacionais)</text>')
svg_parts.append('  <rect x="680" y="374" width="12" height="12" rx="2" fill="#2563eb"/>')
svg_parts.append('  <text x="697" y="384" fill="#334155" font-family="system-ui, sans-serif" font-size="12">Dentro do SLA</text>')
svg_parts.append('  <rect x="800" y="374" width="12" height="12" rx="2" fill="#dc2626"/>')
svg_parts.append('  <text x="817" y="384" fill="#334155" font-family="system-ui, sans-serif" font-size="12">SLA Estourado</text>')
svg_parts.append('  <line x1="40" y1="484" x2="916" y2="484" stroke="#cbd5e1" stroke-width="1"/>')

step_x = 850.0 / max(len(sorted_days), 1)
for idx, dia in enumerate(sorted_days):
    ok_c = daily_counts[dia]["ok"]
    no_c = daily_counts[dia]["estouro"]
    cx = int(48 + idx * step_x)
    h_ok = ok_c * 13
    h_no = no_c * 13
    if ok_c > 0:
        svg_parts.append(f'  <rect x="{cx}" y="{484 - h_ok}" width="20" height="{h_ok}" rx="2" fill="#2563eb"/>')
    if no_c > 0:
        svg_parts.append(f'  <rect x="{cx}" y="{484 - h_ok - h_no}" width="20" height="{h_no}" rx="2" fill="#dc2626"/>')
    tot_d = ok_c + no_c
    svg_parts.append(f'  <text x="{cx+10}" y="{480 - h_ok - h_no}" text-anchor="middle" fill="#0f172a" font-family="system-ui, sans-serif" font-size="11" font-weight="700">{tot_d}</text>')
    svg_parts.append(f'  <text x="{cx+10}" y="502" text-anchor="middle" fill="#475569" font-family="system-ui, sans-serif" font-size="11">{dia[:2]}</text>')
    if dia == "18/11":
        svg_parts.append(f'  <text x="{cx+10}" y="399" text-anchor="middle" fill="#b91c1c" font-family="system-ui, sans-serif" font-size="11" font-weight="700">18/11 (simulado): Token 401 vencido (6 no Limbo)</text>')
    if dia == "23/11":
        svg_parts.append(f'  <text x="{cx+10}" y="446" text-anchor="middle" fill="#047857" font-family="system-ui, sans-serif" font-size="11" font-weight="700">23/11: Pós-RCA (42m OK)</text>')

svg_parts.append('  <text x="480" y="515" text-anchor="middle" fill="#64748b" font-family="system-ui, sans-serif" font-size="11">Dia de Novembro/2026</text>')
svg_parts.append('</svg>\n')
SVG_PATH.write_text("\n".join(svg_parts), encoding="utf-8")

# 2) Generate standalone interactive HTML dashboard (zero external dependencies, works offline & on GitHub Pages)
data_json = json.dumps(records, ensure_ascii=False)
html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Painel Interativo — Sustentação Jornada WhatsApp</title>
  <style>
    :root {{
      --bg: #f8fafc; --card: #ffffff; --border: #e2e8f0; --text: #0f172a;
      --muted: #64748b; --primary: #1d4ed8; --danger: #dc2626; --ok: #059669; --warn: #d97706;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); font-size: 14px; }}
    header {{ background: #0f172a; color: #f8fafc; padding: 16px 24px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; }}
    header h1 {{ margin: 0; font-size: 18px; }}
    header p {{ margin: 4px 0 0; color: #94a3b8; font-size: 12px; }}
    .wrap {{ max-width: 1180px; margin: 0 auto; padding: 18px 20px 36px; }}
    .filters {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; background: var(--card); padding: 12px; border-radius: 10px; border: 1px solid var(--border); margin-bottom: 16px; }}
    .filters label {{ display: block; font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; margin-bottom: 4px; }}
    .filters select, .filters button {{ width: 100%; padding: 7px 9px; border-radius: 6px; border: 1px solid var(--border); font-size: 13px; background: #fff; cursor: pointer; }}
    .filters button {{ background: #f1f5f9; font-weight: 600; align-self: end; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 16px; }}
    .kpi {{ background: var(--card); border: 1px solid var(--border); border-left: 5px solid var(--primary); border-radius: 10px; padding: 14px 16px; }}
    .kpi.danger {{ border-left-color: var(--danger); }}
    .kpi.warn {{ border-left-color: var(--warn); }}
    .kpi.ok {{ border-left-color: var(--ok); }}
    .kpi .lbl {{ font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; }}
    .kpi .val {{ font-size: 26px; font-weight: 800; margin: 4px 0; font-variant-numeric: tabular-nums; }}
    .kpi .sub {{ font-size: 12px; color: var(--muted); }}
    .grid2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 14px; margin-bottom: 16px; }}
    .panel {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px; }}
    .panel h2 {{ margin: 0 0 12px; font-size: 14px; }}
    .bar-row {{ display: grid; grid-template-columns: 140px 1fr 115px; align-items: center; gap: 8px; margin-bottom: 9px; font-size: 12px; }}
    .bar-track {{ background: #f1f5f9; height: 14px; border-radius: 4px; overflow: hidden; }}
    .bar-fill {{ height: 100%; background: var(--primary); border-radius: 4px; }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
    th, td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap; }}
    th {{ background: #f8fafc; color: var(--muted); font-weight: 700; }}
    .badge {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 11px; font-weight: 700; }}
    .b-p1, .b-nao {{ background: #fee2e2; color: #991b1b; }}
    .b-p2 {{ background: #fef3c7; color: #92400e; }}
    .b-p3 {{ background: #dbeafe; color: #1e40af; }}
    .b-p4, .b-sim {{ background: #d1fae5; color: #065f46; }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Painel Interativo — Sustentação da Jornada de Emissão via WhatsApp</h1>
      <p>Espelho dinâmico de <code>base-incidentes-emissao.csv</code> (30 registros simulados · Nov/2026) · Alternativa leve ao Power BI Desktop</p>
    </div>
  </header>
  <div class="wrap">
    <div class="filters">
      <div><label for="f-sev">Severidade</label><select id="f-sev" onchange="render()"><option value="">Todas (P1 a P4)</option><option>P1</option><option>P2</option><option>P3</option><option>P4</option></select></div>
      <div><label for="f-etapa">Etapa da Falha</label><select id="f-etapa" onchange="render()"><option value="">Todas as etapas</option><option>Pagamento</option><option>Fila_Emissao</option><option>Retorno_API</option><option>Disparo_WhatsApp</option></select></div>
      <div><label for="f-erro">Código de Erro API</label><select id="f-erro" onchange="render()"><option value="">Todos os códigos</option><option>WEBHOOK_401_UNAUTHORIZED</option><option>HTTP_504_TIMEOUT</option><option>WPP_131026_UNDELIVERABLE</option><option>ERR_CIA_AEREA_TARIFA</option><option>NONE</option></select></div>
      <div><label for="f-time">Time Responsável</label><select id="f-time" onchange="render()"><option value="">Todos os times</option><option>Motor_Emissao</option><option>Integracoes_API</option><option>Sustentacao_N1</option><option>Atendimento_Humano</option></select></div>
      <div><label>&nbsp;</label><button onclick="resetFilters()">Limpar filtros</button></div>
    </div>

    <div class="kpis" id="kpis"></div>

    <div class="grid2">
      <div class="panel"><h2>Compliance de SLA por Severidade (Meta >= 95%)</h2><div id="chart-sev"></div></div>
      <div class="panel"><h2>Volume por Código de Erro (codigo_erro_api)</h2><div id="chart-err"></div></div>
    </div>

    <div class="panel">
      <h2>Fila Operacional de Chamados (ordenada por menor janela até o embarque)</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Chamado</th><th>Pedido</th><th>Abertura</th><th>Voo em</th><th>Sev.</th><th>Etapa</th><th>Código Erro</th><th>WhatsApp</th><th>Time</th><th>Duração</th><th>SLA</th></tr>
          </thead>
          <tbody id="tbody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <script>
    const DATA = {data_json};
    function resetFilters() {{
      ['f-sev','f-etapa','f-erro','f-time'].forEach(id => document.getElementById(id).value = '');
      render();
    }}
    function render() {{
      const sev = document.getElementById('f-sev').value;
      const etapa = document.getElementById('f-etapa').value;
      const erro = document.getElementById('f-erro').value;
      const time = document.getElementById('f-time').value;
      const rows = DATA.filter(r =>
        (!sev || r.severidade === sev) &&
        (!etapa || r.etapa_falha === etapa) &&
        (!erro || r.codigo_erro_api === erro) &&
        (!time || r.time_responsavel === time)
      ).sort((a,b) => a.horas_ate_embarque - b.horas_ate_embarque);

      const n = rows.length;
      const sim = rows.filter(r => r.sla_atingido === 'Sim').length;
      const slaPct = n ? (sim * 100 / n).toFixed(2).replace('.',',') + '%' : '0%';
      const mttrMin = n ? (rows.reduce((s,r) => s + r.duracao_min, 0) / n) : 0;
      const mttrH = (mttrMin / 60).toFixed(2).replace('.',',') + ' h';
      const limbo = rows.filter(r => r.etapa_falha === 'Disparo_WhatsApp' && r.status_whatsapp === 'Nao_Disparado').length;
      const wppFail = rows.filter(r => r.status_whatsapp === 'Failed' || r.status_whatsapp === 'Nao_Disparado').length;

      document.getElementById('kpis').innerHTML = `
        <div class="kpi"><div class="lbl">Chamados Filtrados</div><div class="val">${{n}}</div><div class="sub">Base total: 30 registros</div></div>
        <div class="kpi ${{n && (sim/n)<0.95 ? 'danger' : 'ok'}}"><div class="lbl">SLA Compliance</div><div class="val">${{slaPct}}</div><div class="sub">${{sim}} dentro · ${{n - sim}} fora</div></div>
        <div class="kpi"><div class="lbl">MTTR Médio</div><div class="val">${{mttrH}}</div><div class="sub">${{mttrMin.toFixed(1).replace('.',',')}} minutos</div></div>
        <div class="kpi ${{limbo > 0 ? 'warn' : 'ok'}}"><div class="lbl">Limbo Pós-Emissão</div><div class="val">${{limbo}}</div><div class="sub">Falha/Não envio WhatsApp: ${{wppFail}}</div></div>
      `;

      const sevs = ['P1','P2','P3','P4'];
      document.getElementById('chart-sev').innerHTML = sevs.map(s => {{
        const sub = rows.filter(r => r.severidade === s);
        const pct = sub.length ? (sub.filter(r => r.sla_atingido === 'Sim').length * 100 / sub.length) : 0;
        const col = pct < 80 ? '#dc2626' : '#2563eb';
        return `<div class="bar-row"><strong>${{s}} (${{sub.length}})</strong><div class="bar-track"><div class="bar-fill" style="width:${{pct}}%;background:${{col}}"></div></div><span>${{pct.toFixed(1).replace('.',',')}}% SLA</span></div>`;
      }}).join('');

      const codes = ['WEBHOOK_401_UNAUTHORIZED','NONE','HTTP_504_TIMEOUT','WPP_131026_UNDELIVERABLE','ERR_CIA_AEREA_TARIFA'];
      document.getElementById('chart-err').innerHTML = codes.map(c => {{
        const cnt = rows.filter(r => r.codigo_erro_api === c).length;
        const pct = n ? (cnt * 100 / n) : 0;
        return `<div class="bar-row"><code style="font-size:11px">${{c.replace('_UNAUTHORIZED','').replace('_UNDELIVERABLE','')}}</code><div class="bar-track"><div class="bar-fill" style="width:${{pct}}%"></div></div><span><strong>${{cnt}}</strong> (${{pct.toFixed(0)}}%)</span></div>`;
      }}).join('');

      document.getElementById('tbody').innerHTML = rows.map(r => `
        <tr>
          <td><code>${{r.id_chamado}}</code></td>
          <td><code>${{r.id_pedido}}</code></td>
          <td>${{r.data_abertura.slice(5,16)}}</td>
          <td><strong>${{r.horas_ate_embarque}}h</strong></td>
          <td><span class="badge b-${{r.severidade.toLowerCase()}}">${{r.severidade}}</span></td>
          <td>${{r.etapa_falha}}</td>
          <td><code>${{r.codigo_erro_api}}</code></td>
          <td>${{r.status_whatsapp}}</td>
          <td>${{r.time_responsavel}}</td>
          <td>${{r.duracao_min}} min</td>
          <td><span class="badge b-${{r.sla_atingido.toLowerCase()}}">${{r.sla_atingido}}</span></td>
        </tr>
      `).join('');
    }}
    render();
  </script>
</body>
</html>
"""
HTML_PATH.write_text(html_content, encoding="utf-8")
print(f"Generated {SVG_PATH} ({SVG_PATH.stat().st_size} bytes) and {HTML_PATH} ({HTML_PATH.stat().st_size} bytes)")
