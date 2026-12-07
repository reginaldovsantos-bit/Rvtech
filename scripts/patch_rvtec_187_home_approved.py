#!/usr/bin/env python3
"""Aplica os ajustes aprovados para a Aba Início da RVTEC 1.8.7."""
from pathlib import Path
import re
import sys

path = Path(sys.argv[1] if len(sys.argv) > 1 else "app/src/main/assets/index.html")
html = path.read_text(encoding="utf-8")
original = html

# Padroniza o nome do atalho principal da tela inicial.
html, n_home = re.subn(r'Iniciar\s*/\s*acompanhar manutenção', 'Iniciar manutenção', html, count=1)
if n_home != 1 and 'onclick="rvtecHomeMaintenanceEntryOpen()">Iniciar manutenção</button>' not in html:
    raise SystemExit("Atalho principal de manutenção não encontrado.")

# Mantém os sete cartões do painel com dimensões uniformes.
style_id = "rvtec-187-home-approved-fixes"
if style_id not in html:
    css = """
<style id="rvtec-187-home-approved-fixes">
/* RVTEC 1.8.7 — cartões uniformes e status sem animação. */
#inicio>.grid{grid-auto-rows:1fr;align-items:stretch}
#inicio>.grid>.stat{box-sizing:border-box;min-width:0;min-height:116px;height:100%;margin:0;display:flex;flex-direction:column;justify-content:space-between;gap:8px;padding:14px}
#inicio>.grid>.stat>span{display:block;line-height:1.25;min-height:32px}
#inicio>.grid>.stat>strong{display:block;margin-top:auto}
#inicio>.grid>.stat>.rvtec-stopped-machine-name{margin-top:4px}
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
        raise SystemExit("Não encontrei </head>.")
    html = html.replace("</head>", css + chr(10) + "</head>", 1)

# Atualiza indicadores após sincronização.
prod_start = html.find("if(userProfile.role==='production')")
if prod_start < 0:
    raise SystemExit("Bloco de sincronização do perfil de produção não encontrado.")
prod_end = html.find("setCloudStatus('Nuvem: sincronizando...')", prod_start)
if prod_end < 0:
    raise SystemExit("Fim do bloco de sincronização do perfil de produção não encontrado.")
prod_block = html[prod_start:prod_end]
if "render();" not in prod_block:
    prod_block, n = re.subn(r'(await rvtecLoadRequests\(\);)', r'\1' + chr(10) + '  render();', prod_block, count=1)
    if n != 1:
        raise SystemExit("Não consegui inserir atualização no perfil de produção.")
    html = html[:prod_start] + prod_block + html[prod_end:]

sync_marker = "setCloudStatus('Nuvem: conectado • '+(canEditData()?'sincronização ativa':'consulta somente'));"
if sync_marker not in html:
    raise SystemExit("Fechamento da sincronização geral não encontrado.")
sync_pos = html.find(sync_marker)
if "render();" not in html[max(0, sync_pos - 350):sync_pos]:
    html = html.replace(sync_marker, "render();" + chr(10) + "  " + sync_marker, 1)

# Linha do tempo conjunta de paradas e OS.
if "sort((a,b)=>b.time-a.time)" not in html:
    recent_pattern = re.compile(r"let recent=.*?\n\$\('recent'\)\.innerHTML=.*?;", re.S)
    new_recent = """const recentItems=[
 ...db.stops.map(s=>({date:s.start||s.created||s.date,text:'Parada: '+mname(s.machine)+' — '+(s.cause||'Causa não informada')})),
 ...db.orders.map(o=>({date:o.created||o.createdAt||o.serviceStartAt||o.startedAt||o.date,text:'OS: '+mname(o.machine)+' — '+(o.status||'Status não informado')}))
].map(item=>({...item,time:new Date(item.date||0).getTime()}))
 .filter(item=>Number.isFinite(item.time)&&item.time>0)
 .sort((a,b)=>b.time-a.time)
 .slice(0,5);
$('recent').innerHTML=recentItems.length?recentItems.map(item=>'• <b>'+new Date(item.time).toLocaleString('pt-BR')+'</b> — '+esc(item.text)).join('<br>'):'Nenhuma movimentação registrada.';"""
    html, n = recent_pattern.subn(lambda m: new_recent, html, count=1)
    if n != 1:
        raise SystemExit("Bloco original de últimas movimentações não encontrado.")

if html != original:
    path.write_text(html, encoding="utf-8")
    print("Correções aplicadas:", path)
else:
    print("Nenhuma alteração necessária.")

assert 'onclick="rvtecHomeMaintenanceEntryOpen()">Iniciar manutenção</button>' in html
assert style_id in html
assert "#inicio>.grid>.stat{box-sizing:border-box" in html
assert "sort((a,b)=>b.time-a.time)" in html
assert "render();" in html[prod_start:html.find("setCloudStatus('Nuvem: sincronizando...')", prod_start)]
assert "render();" in html[max(0, html.find(sync_marker)-350):html.find(sync_marker)]
print("OK: atalho, cartões uniformes, status e sincronização validados.")
