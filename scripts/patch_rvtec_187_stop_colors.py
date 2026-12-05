from pathlib import Path

p = Path("app/src/main/assets/index.html")
html = p.read_text(encoding="utf-8")

css = """
/* RVTEC 1.8.7 — cores padronizadas em painel, máquinas e paradas */
.rvtec-stop-card{border:2px solid transparent;border-radius:14px;padding:12px;transition:background-color .2s,border-color .2s}
.rvtec-stop-state{display:inline-flex;align-items:center;padding:6px 10px;border-radius:8px;font-size:12px;font-weight:900;letter-spacing:.03em;margin:0 0 9px}
.rvtec-stop-card.rvtec-stop-red{background:#fff0f0;border-color:#c62828}
.rvtec-stop-card.rvtec-stop-red .rvtec-stop-state{background:#c62828;color:#fff;animation:rvtecStopBlink 5s ease-in-out infinite}
.rvtec-stop-card.rvtec-stop-yellow{background:#fff8df;border-color:#d49b00}
.rvtec-stop-card.rvtec-stop-yellow .rvtec-stop-state{background:#f2c230;color:#302400}
.rvtec-stop-card.rvtec-stop-green{background:#eaf7ef;border-color:#16834b}
.rvtec-stop-card.rvtec-stop-green .rvtec-stop-state{background:#16834b;color:#fff}
@keyframes rvtecStopBlink{0%,100%{opacity:1}50%{opacity:.42}}
.rvtec-machine-tile.rvtec-state-red{background:#c62828!important;color:#fff!important;animation:rvtecTilePulse 5s ease-in-out infinite!important}
.rvtec-machine-tile.rvtec-state-yellow{background:#f2c230!important;color:#302400!important;animation:none!important}
.rvtec-machine-tile.rvtec-state-green{background:#16834b!important;color:#fff!important;animation:none!important}
@keyframes rvtecTilePulse{0%,100%{filter:brightness(1)}50%{filter:brightness(.62)}}
#rvtecStoppedMachinesCard.rvtec-has-stopped{background:#fff0f0!important;border:2px solid #c62828!important;color:#8f1d1d}
#rvtecStoppedMachinesCard.rvtec-has-stopped strong{color:#c62828!important}
#rvtecAttendanceMachinesCard.attendance-active{background:#fff8df!important;border:2px solid #d49b00!important;color:#735400}
#rvtecAttendanceMachinesCard.attendance-active strong{color:#8a6500!important}
#rvtecMachinesOperatingCard{background:#eaf7ef!important;border:2px solid #16834b!important;color:#16633d}
#rvtecMachinesOperatingCard strong{color:#16834b!important}
"""
if "RVTEC 1.8.7 — cores de estado das paradas" not in html:
    if "</style>" not in html:
        raise SystemExit("CSS principal não encontrado; patch cancelado.")
    html = html.replace("</style>", css + "\n</style>", 1)

old = """$('stopList').innerHTML=db.stops.length?db.stops.map(s=>{let a=toLocalInput(s.start),b=s.end?toLocalInput(s.end):'';return `<div class="item"><div style="flex:1;min-width:0"><h3>${esc(mname(s.machine))} — ${esc(s.cause)}"""
new = """$('stopList').innerHTML=db.stops.length?db.stops.map(s=>{let a=toLocalInput(s.start),b=s.end?toLocalInput(s.end):'',machineState=s.end?{key:'green',label:'LIBERADA'}:rvtecMachineState(s.machine),stopLabel=machineState.key==='yellow'?'EM ATENDIMENTO':machineState.key==='green'?'LIBERADA':'AGUARDANDO TÉCNICO';return `<div class="item rvtec-stop-card rvtec-stop-${machineState.key}"><div style="flex:1;min-width:0"><span class="rvtec-stop-state">${stopLabel}</span><h3>${esc(mname(s.machine))} — ${esc(s.cause)}"""
if old not in html:
    raise SystemExit("Renderização da lista de paradas da fonte 1.8.7 não corresponde; patch cancelado.")
html = html.replace(old, new, 1)


# Padroniza o esquema de cores também no painel geral e na grade de máquinas.
dashboard_old = """const attendanceMachines=db.machines.filter(m=>rvtecMachineState(m.id).key==='yellow');
$('sAttendanceMachines').textContent=attendanceMachines.length;"""
dashboard_new = """const attendanceMachines=db.machines.filter(m=>rvtecMachineState(m.id).key==='yellow');
$('sAttendanceMachines').textContent=attendanceMachines.length;
$('rvtecStoppedMachinesCard').classList.toggle('rvtec-has-stopped',stoppedMachines>0);
$('sOperatingMachines').textContent=db.machines.filter(m=>rvtecMachineState(m.id).key==='green').length;"""
if dashboard_old in html and "sOperatingMachines" in html:
    html = html.replace(dashboard_old, dashboard_new, 1)
elif "rvtec-has-stopped" not in html or "sOperatingMachines" not in html:
    raise SystemExit("Trecho do painel geral não encontrado; patch cancelado.")


if "rvtec-stop-card rvtec-stop-" not in html or "AGUARDANDO TÉCNICO" not in html:
    raise SystemExit("Verificação pós-patch falhou.")
if 'id="rvtec-openrouter-165-runtime"' not in html or 'request("/models")' not in html or 'request("/chat"' not in html:
    raise SystemExit("Runtime OpenRouter não encontrado; patch cancelado.")
p.write_text(html, encoding="utf-8")
print("OK: paradas por cores; estados derivados de rvtecMachineState; OpenRouter preservado.")
