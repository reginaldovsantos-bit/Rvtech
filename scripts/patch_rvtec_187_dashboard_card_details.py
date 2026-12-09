from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Preserve string/UUID machine IDs in clickable cards.
bad = 'onclick="rvtecOpenMachineDetails(${Number(m.id)})"'
good = 'onclick="rvtecOpenMachineDetails(${JSON.stringify(String(m.id))})"'
if bad in s:
    s = s.replace(bad, good)
elif good not in s:
    raise SystemExit("Renderização dos cartões de máquina não encontrada.")

# An open OS appears in the fixed red card until a technician accepts it.
start = s.find("function rvtecUpdateDashboardOrderAlert(){")
rotate = s.find("function rvtecRotateDashboardOrderAlert(){", start)
if start < 0 or rotate < 0:
    raise SystemExit("Funções do cartão vermelho não encontradas.")
end = s.find("\n}", rotate) + 2
if end < 2:
    raise SystemExit("Fim da função de alternância não encontrado.")
red = r"""function rvtecStoppedCardItems(){
 const active=o=>!['concluída','concluida','cancelada','closed','finished'].includes(String(o.status||'').toLowerCase());
 const items=[];
 (db.orders||[]).filter(o=>active(o)&&!o.acknowledgedAt&&!o.acceptedAtOriginal&&String(o.status||'').toLowerCase()!=='em atendimento'&&!o.finished).forEach(o=>{
  const m=(db.machines||[]).find(x=>String(x.id)===String(o.machine));
  const raw=String(m?.code||m?.name||mname(o.machine)).trim(),match=raw.match(/\d+/);
  const number=match?match[0]:raw||'—';
  const specialty=o.specialty||o.area||'Especialidade não informada';
  const label='Máquina nº '+number+'\\nEspecialidade: '+specialty;
  if(!items.includes(label))items.push(label);
 });
 return items;
}
function rvtecUpdateDashboardOrderAlert(){
 const card=$('rvtecStoppedMachinesCard'),nameEl=$('rvtecStoppedMachineName');
 if(!card||!nameEl||!db)return;
 const items=rvtecStoppedCardItems();
 card.classList.toggle('rvtec-order-alert',items.length>0);
 if(!items.length){nameEl.textContent='';rvtecStoppedNumberIndex=0;return;}
 rvtecStoppedNumberIndex=rvtecStoppedNumberIndex%items.length;
 nameEl.textContent=items[rvtecStoppedNumberIndex];
}
function rvtecRotateDashboardOrderAlert(){
 const items=rvtecStoppedCardItems();
 if(items.length>1)rvtecStoppedNumberIndex=(rvtecStoppedNumberIndex+1)%items.length;
 rvtecUpdateDashboardOrderAlert();
}"""
s = s[:start] + red + s[end:]

# Acceptance, not the later service-start action, moves an OS to yellow.
old_started = """function rvtecStartedOrderForMachine(machineId){
 return (db.orders||[]).find(o=>!!o.startedAt&&String(o.machine)===String(machineId)&&o.status!=='Concluída'&&o.status!=='Cancelada');
}"""
new_started = """function rvtecStartedOrderForMachine(machineId){
 return (db.orders||[]).find(o=>String(o.machine)===String(machineId)&&o.status!=='Concluída'&&o.status!=='Cancelada'&&(!!o.acknowledgedAt||!!o.acceptedAtOriginal||String(o.status||'').toLowerCase()==='em atendimento'));
}"""
if old_started in s:
    s = s.replace(old_started, new_started, 1)
elif new_started not in s:
    raise SystemExit("Função que identifica OS assumida não encontrada.")

# Yellow card lists only accepted/in-attendance OS, with technician, machine and specialty.
a = s.find("let rvtecAttendanceNumberIndex=0;")
b = s.find("let rvtecSelectedMachineId", a)
if a < 0 or b < 0:
    raise SystemExit("Bloco do cartão Atendimento não encontrado.")
yellow = r"""let rvtecAttendanceNumberIndex=0;
function rvtecAttendanceMachineItems(){
 return (db.orders||[]).filter(o=>{
  const status=String(o.status||'').toLowerCase();
  return !['concluída','concluida','cancelada','closed','finished'].includes(status)&&(!!o.acknowledgedAt||!!o.acceptedAtOriginal||status==='em atendimento');
 }).map(o=>{
  const m=(db.machines||[]).find(x=>String(x.id)===String(o.machine));
  const raw=String(m?.code||m?.name||mname(o.machine)).trim(),match=raw.match(/\d+/),number=match?match[0]:raw||'—';
  const specialty=o.specialtyAtAcceptance||o.specialty||o.area||'Especialidade não informada';
  const technician=o.acceptedBy||o.assignee||o.startedBy||o.assignedTechnicianName||'Técnico não identificado';
  return {technician,machine:number,specialty};
 });
}
function rvtecRenderAttendanceMachineNumber(){
 const el=$('rvtecAttendanceMachineNames');if(!el)return;
 const items=rvtecAttendanceMachineItems();
 if(!items.length){el.innerHTML='Nenhuma máquina em atendimento';rvtecAttendanceNumberIndex=0;return;}
 rvtecAttendanceNumberIndex=rvtecAttendanceNumberIndex%items.length;
 const item=items[rvtecAttendanceNumberIndex];
 el.innerHTML='<div class="rvtec-attendance-tech">TÉCNICO: '+esc(item.technician)+'</div><div class="rvtec-attendance-machine">MÁQUINA Nº '+esc(item.machine)+'</div><div class="rvtec-attendance-specialty">ESPECIALIDADE: '+esc(item.specialty)+'</div>';
}
function rvtecRotateAttendanceMachineNumber(){
 const items=rvtecAttendanceMachineItems();
 if(items.length>1)rvtecAttendanceNumberIndex=(rvtecAttendanceNumberIndex+1)%items.length;
 rvtecRenderAttendanceMachineNumber();
}
"""
s = s[:a] + yellow + s[b:]

# Keep the red state static: no blink, pulse, or filter animation.
style = r"""
<style id="rvtec-dashboard-red-static">
#rvtecStoppedMachinesCard,#rvtecStoppedMachinesCard.rvtec-order-alert,
.rvtec-stop-card.rvtec-stop-red,.rvtec-machine-tile.rvtec-state-red{
 animation:none!important;filter:none!important;transition:none!important;
}
#rvtecStoppedMachinesCard.rvtec-order-alert{background:#c62828!important;color:#fff!important}
</style>
"""
if 'id="rvtec-dashboard-red-static"' not in s:
    pos = s.lower().rfind("</body>")
    s = s[:pos] + style + s[pos:] if pos >= 0 else s + style

p.write_text(s, encoding="utf-8")
print("OK: OS aberta fica no vermelho estático; aceite move para amarelo; cartões exibem os dados corretos.")

# Ensure the red dashboard tile has no decorative white corner overlay.
if 'id="rvtec-dashboard-red-static"' in s:
    s = s.replace('#rvtecStoppedMachinesCard.rvtec-order-alert{background:#c62828!important;color:#fff!important}',
                  '#rvtecStoppedMachinesCard.rvtec-order-alert{background:#c62828!important;color:#fff!important}\n#rvtecStoppedMachinesCard:after,#rvtecStoppedMachinesCard.rvtec-order-alert:after{display:none!important;content:none!important}')
