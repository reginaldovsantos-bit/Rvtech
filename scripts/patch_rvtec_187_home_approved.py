#!/usr/bin/env python3
"""Aplica somente as quatro correções aprovadas para a Aba Início da RVTEC 1.8.7."""
from pathlib import Path
import re
import sys

path = Path(sys.argv[1] if len(sys.argv) > 1 else "app/src/main/assets/index.html")
html = path.read_text(encoding="utf-8")
original = html

# 1) Identificação visual correta da versão.
version_pattern = re.compile(r'(<span class="rvtec-version">)v1\\.8\\.[57](</span>)')
html, version_count = version_pattern.subn(r'\\g<1>v1.8.7\\g<2>', html)
if version_count == 0 and '<span class="rvtec-version">v1.8.7</span>' not in html:
    raise SystemExit("Não encontrei a identificação visual esperada (v1.8.5/v1.8.7).")

# 2) Atualiza indicadores após sincronização.
production_marker = "   await rvtecLoadRequests();\\n   return true;"
if production_marker in html:
    html = html.replace(production_marker,
                        "   await rvtecLoadRequests();\\n   render();\\n   return true;", 1)
elif "   await rvtecLoadRequests();\\n   render();\\n   return true;" not in html:
    raise SystemExit("Fluxo de sincronização do perfil de produção não encontrado.")

sync_marker = "  setCloudStatus('Nuvem: conectado • '+(canEditData()?'sincronização ativa':'consulta somente'));"
if sync_marker in html:
    pos = html.find(sync_marker)
    before = html[max(0, pos-220):pos]
    if not re.search(r'\\brender\\(\\);\\s*$', before):
        html = html.replace(sync_marker, "  render();\\n" + sync_marker, 1)
elif "render();\\n  setCloudStatus('Nuvem: conectado • '" not in html:
    raise SystemExit("Fechamento do fluxo de sincronização da nuvem não encontrado.")

# 3) Ordena paradas e OS numa linha do tempo única.
old_recent = """let recent=[...db.stops.slice(0,3).map(s=>`Parada: ${mname(s.machine)} — ${s.cause}`),...db.orders.slice(0,2).map(o=>`OS: ${mname(o.machine)} — ${o.status}`)].slice(0,5);
$('recent').innerHTML=recent.length?recent.map(x=>`• ${esc(x)}`).join('<br>'):'Nenhuma movimentação registrada.';"""
new_recent = """const recentItems=[
 ...db.stops.map(s=>({date:s.start||s.created||s.date,text:`Parada: ${mname(s.machine)} — ${s.cause||'Causa não informada'}`})),
 ...db.orders.map(o=>({date:o.created||o.createdAt||o.serviceStartAt||o.startedAt||o.date,text:`OS: ${mname(o.machine)} — ${o.status||'Status não informado'}`}))
].map(item=>({...item,time:new Date(item.date||0).getTime()}))
 .filter(item=>Number.isFinite(item.time)&&item.time>0)
 .sort((a,b)=>b.time-a.time)
 .slice(0,5);
$('recent').innerHTML=recentItems.length?recentItems.map(item=>`• <b>${new Date(item.time).toLocaleString('pt-BR')}</b> — ${esc(item.text)}`).join('<br>'):'Nenhuma movimentação registrada.';"""
if old_recent in html:
    html = html.replace(old_recent, new_recent, 1)
elif "sort((a,b)=>b.time-a.time)" not in html:
    raise SystemExit("Bloco original de últimas movimentações não corresponde ao esperado.")

# 4) Vermelho fixo, sem piscar, para máquina parada.
style_id = "rvtec-187-home-approved-fixes"
if style_id not in html:
    css = """
<style id="rvtec-187-home-approved-fixes">
/* RVTEC 1.8.7 — correções aprovadas para a Aba Início. */
.rvtec-stop-card.rvtec-stop-red{background:#c62828!important;border:2px solid #8f1515!important;color:#fff!important;animation:none!important;filter:none!important;opacity:1!important}
.rvtec-stop-card.rvtec-stop-red .rvtec-stop-state{background:#8f1515!important;color:#fff!important;animation:none!important;filter:none!important;opacity:1!important}
.rvtec-machine-tile.rvtec-state-red{background:#c62828!important;color:#fff!important;animation:none!important;filter:none!important;opacity:1!important}
.rvtec-state-red:before{animation:none!important;opacity:1!important}
nav button.rvtec-machine-stopped{background:#b91c1c!important;color:#fff!important;animation:none!important;filter:none!important;opacity:1!important}
.rvtec-os-alert,.rvtec-os-alert .rvtec-alert-dot,#rvtecOsAlertPanel{animation:none!important;opacity:1!important}
#rvtecMachineStopBanner.show{background:#fff1f2!important;color:#991b1b!important;animation:none!important}
</style>
"""
    if "</head>" not in html:
        raise SystemExit("Não encontrei </head> para inserir a regra visual.")
    html = html.replace("</head>", css + "\\n</head>", 1)

if html != original:
    path.write_text(html, encoding="utf-8")
    print(f"Correções da Aba Início aplicadas em {path}.")
else:
    print("Aba Início já continha as quatro correções aprovadas.")

assert '<span class="rvtec-version">v1.8.7</span>' in html
assert "sort((a,b)=>b.time-a.time)" in html
assert style_id in html
assert "render();\\n  setCloudStatus('Nuvem: conectado • '" in html
assert "await rvtecLoadRequests();\\n   render();\\n   return true;" in html
print("OK: quatro verificações da Aba Início passaram.")
