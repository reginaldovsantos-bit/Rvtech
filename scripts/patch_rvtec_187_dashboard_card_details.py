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

# An open OS stays red until the technician actually starts the service.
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
 (db.orders||[]).filter(o=>active(o)&&!o.startedAt&&!o.finished).forEach(o=>{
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

# Only the service-start action moves an OS to yellow.
old_started = """function rvtecStartedOrderForMachine(machineId){
 return (db.orders||[]).find(o=>!!o.startedAt&&String(o.machine)===String(machineId)&&o.status!=='Concluída'&&o.status!=='Cancelada');
}"""
new_started = """function rvtecStartedOrderForMachine(machineId){
 return (db.orders||[]).find(o=>!!o.startedAt&&String(o.machine)===String(machineId)&&o.status!=='Concluída'&&o.status!=='Cancelada');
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
  return !['concluída','concluida','cancelada','closed','finished'].includes(status)&&!!o.startedAt;
 }).map(o=>{
  const m=(db.machines||[]).find(x=>String(x.id)===String(o.machine));
  const raw=String(m?.code||m?.name||mname(o.machine)).trim(),match=raw.match(/\d+/),number=match?match[0]:raw||'—';
  const specialty=o.specialtyAtAcceptance||o.specialty||o.area||'Especialidade não informada';
  const technician=o.acceptedBy||o.technician||o.assignee||o.startedBy||o.assignedTechnicianName||'Técnico não identificado';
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
print("OK: OS aberta fica vermelha até iniciar o serviço; aceite não muda para amarelo; cartões exibem os dados corretos.")

# Ensure the red dashboard tile has no decorative white corner overlay.
if 'id="rvtec-dashboard-red-static"' in s:
    s = s.replace('#rvtecStoppedMachinesCard.rvtec-order-alert{background:#c62828!important;color:#fff!important}',
                  '#rvtecStoppedMachinesCard.rvtec-order-alert{background:#c62828!important;color:#fff!important}\n#rvtecStoppedMachinesCard:after,#rvtecStoppedMachinesCard.rvtec-order-alert:after{display:none!important;content:none!important}')


# Unify the former "accept" and "start" actions into one technician action.
# The final wrapper calls the existing start handler, preserving its permission and QR checks.
unified = r"""
<script id="rvtec-single-start-action">
(function(){
 function startOnce(id){
  if(typeof window.rvtecStartFromApontamento==='function') return window.rvtecStartFromApontamento(id);
  return alert('Não foi possível iniciar o atendimento. Atualize a tela e tente novamente.');
 }
 window.rvtecAcknowledgeOrder=startOnce;
 window.rvtecStartOrder=startOnce;
})();
</script>
"""
if 'id="rvtec-single-start-action"' not in s:
    pos=s.lower().rfind("</body>")
    if pos < 0: raise SystemExit("HTML sem fechamento BODY para unificar os botões.")
    s=s[:pos]+unified+"\\n"+s[pos:]
# IA diagnosis is available after the single start action, not after a separate acceptance.
s=s.replace("!o.acknowledgedAt)return alert('O diagnóstico IA fica disponível após aceitar a OS.')",
            "!o.startedAt)return alert('O diagnóstico IA fica disponível após iniciar o atendimento.')")
p.write_text(s, encoding="utf-8")
print("OK: Aceitar e Iniciar executam a mesma ação; início registra técnico e horário.")
