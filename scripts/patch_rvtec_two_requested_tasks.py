from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Keep IDs as strings: Firebase/Firestore IDs may not be numeric.
old = 'rvtecOpenMachineDetails(${Number(m.id)})'
new = 'rvtecOpenMachineDetails(${JSON.stringify(String(m.id))})'
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("Não encontrei o manipulador original dos cartões de máquina.")

# User's latest rule: rotate one machine at a time every 10 seconds.
for fn in ("rvtecRotateDashboardOrderAlert", "rvtecRotateAttendanceMachineNumber"):
    pattern = rf"setInterval\\(\\s*{fn}\\s*,\\s*\\d+\\s*\\)"
    if not re.search(pattern, s):
        raise SystemExit(f"Temporizador de {fn} não encontrado.")
    s = re.sub(pattern, f"setInterval({fn},10000)", s)

# The dashboard entry routes into the official machine/OS flow.
old_panel = '<div class="panel"><h3>Acesso rápido</h3><div class="actions"><button class="primary" onclick="tab(\\'paradas\\')">＋ Registrar parada</button><button class="secondary" onclick="tab(\\'ordens\\')">＋ Nova ordem</button><button class="secondary" onclick="tab(\\'maquinas\\')">＋ Cadastrar máquina</button></div></div>'
new_panel = '<div class="panel" id="rvtecHomeMaintenanceEntry"><h3>Manutenção</h3><div class="actions"><button class="primary" type="button" onclick="rvtecHomeMaintenanceEntryOpen()">Iniciar / acompanhar manutenção</button><button class="secondary" type="button" onclick="tab(\\'paradas\\')">＋ Registrar parada</button><button class="secondary" type="button" onclick="tab(\\'ordens\\')">＋ Ordens de serviço</button><button class="secondary" type="button" onclick="tab(\\'maquinas\\')">＋ Máquinas</button></div><small class="muted">A abertura e o atendimento usam a OS oficial, sem criar registros paralelos.</small></div>'
if old_panel in s:
    s = s.replace(old_panel, new_panel, 1)
elif 'id="rvtecHomeMaintenanceEntry"' not in s:
    raise SystemExit("Bloco Acesso rápido original não encontrado.")

# Add an explicit action to the selected machine's real detail screen.
back = '<button class="secondary" onclick="rvtecBackToMachineGrid()">← Voltar às máquinas</button>'
cta = back + '<button class="primary" type="button" style="margin:8px 0" onclick="rvtecOpenMachineApontamento(${JSON.stringify(String(m.id))})">Iniciar / acompanhar manutenção desta máquina</button>'
if back in s and 'Iniciar / acompanhar manutenção desta máquina' not in s:
    s = s.replace(back, cta, 1)

# The button selects the machine first; rvtecOpenMachineApontamento reuses an
# existing open order or creates one linked to the existing stop, then opens
# the official Apontamentos screen. No parallel OS or stop record is created.
helper = """
function rvtecHomeMaintenanceEntryOpen(){
 const machines=(db&&Array.isArray(db.machines))?db.machines:[];
 if(!machines.length){tab('maquinas');alert('Cadastre uma máquina antes de iniciar a manutenção.');return;}
 tab('maquinas');
 if(machines.length===1){setTimeout(()=>rvtecOpenMachineApontamento(String(machines[0].id)),80);return;}
 alert('Selecione a máquina na grade e toque em “Iniciar / acompanhar manutenção desta máquina”.');
}
"""
if 'function rvtecHomeMaintenanceEntryOpen()' not in s:
    anchor = 'function rvtecGenerateMachineQr('
    if anchor in s:
        s = s.replace(anchor, helper + '\\n' + anchor, 1)
    else:
        anchor = 'function rvtecOpenMachineDetails(id){'
        if anchor not in s:
            raise SystemExit("Não encontrei ponto seguro para inserir o acesso rápido à manutenção.")
        s = s.replace(anchor, helper + '\\n' + anchor, 1)

# Keep dashboard status cards static, as requested; preserve the red/yellow/green
# status classes and only remove animation declarations from the dashboard cards.
s = s.replace('animation:rvtecDashboardStopBlink 2s steps(2,start) infinite', 'animation:none')
s = s.replace('animation:rvtecDashboardNumberBlink 2s steps(2,start) infinite', 'animation:none')

p.write_text(s, encoding="utf-8")
print("OK: acesso à manutenção oficial, IDs de máquinas preservados, QR integrado pelo passo dedicado e rotação de 10 segundos.")
