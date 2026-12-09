from pathlib import Path
import re

p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

# Corrige abertura dos detalhes: IDs podem ser strings/UUIDs; nunca converter para Number.
bad='onclick="rvtecOpenMachineDetails(${Number(m.id)})"'
good='onclick="rvtecOpenMachineDetails(${JSON.stringify(String(m.id))})"'
if bad in s:
    s=s.replace(bad,good)
elif 'onclick="rvtecOpenMachineDetails(${JSON.stringify(String(m.id))})"' not in s:
    raise SystemExit("Renderização dos cartões de máquina não encontrada para corrigir o clique.")


old1="""function rvtecUpdateDashboardOrderAlert(){
 const card=$('rvtecStoppedMachinesCard'),nameEl=$('rvtecStoppedMachineName');
 if(!card||!nameEl||!db)return;
 const numbers=rvtecStoppedMachineNumbers();
 card.classList.toggle('rvtec-order-alert',numbers.length>0);
 if(!numbers.length){nameEl.textContent='';rvtecStoppedNumberIndex=0;return;}
 rvtecNumberIndex=rvtecNumberIndex%numbers.length;
 nameEl.textContent='🔴 MÁQUINA Nº '+numbers[rvtecNumberIndex];
}
function rvtecRotateDashboardOrderAlert(){
 const numbers=rvtecStoppedMachineNumbers();
 if(numbers.length>1)rvtecNumberIndex=(rvtecNumberIndex+1)%numbers.length;
 rvtecUpdateDashboardOrderAlert();
}"""
# Replace the dashboard card source with a unified list from open stops AND open OS.
start=s.find("function rvtecUpdateDashboardOrderAlert(){")
end=s.find("\nfunction rvtecRotateDashboardOrderAlert(){",start)
if start<0 or end<0:
    raise SystemExit("Funções originais do cartão vermelho não encontradas")
end2=s.find("\n}",end)+2
if end2<2: raise SystemExit("Fim da função de alternância não encontrado")
new1=r"""function rvtecStoppedCardItems(){
 const active=o=>!['concluída','concluida','cancelada','closed','finished'].includes(String(o.status||'').toLowerCase());
 const items=[];
 (db.orders||[]).filter(o=>active(o)&&!o.acknowledgedAt&&!o.acceptedAtOriginal&&String(o.status||'').toLowerCase()!=='em atendimento'&&!o.finished).forEach(o=>{
  const m=(db.machines||[]).find(x=>String(x.id)===String(o.machine));
  const raw=String(m?.code||m?.name||mname(o.machine)).trim(),match=raw.match(/\d+/);
  const number=match?match[0]:raw||'—';
  const specialty=o.specialty||o.area||'Especialidade não informada';
  const label='Máquina nº '+number+'\nEspecialidade: '+specialty;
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
s=s[:start]+new1+s[end2:]

# Replace attendance card details to include all three requested fields.
a=s.find("let rvtecAttendanceNumberIndex=0;
function rvtecAttendanceMachineItems(){
 return (db.orders||[]).filter(o=>{
  const status=String(o.status||'').toLowerCase();
  return !['concluída','concluida','cancelada','closed','finished'].includes(status)&&(!!o.acknowledgedAt||!!o.acceptedAtOriginal||status==='em atendimento');
 }).map(o=>{
  const m=(db.machines||[]).find(x=>String(x.id)===String(o.machine));
  const raw=String(m?.code||m?.name||mname(o.machine)).trim(),match=raw.match(/\d+/),number=match?match[0]:raw||'—';
  const specialty=o.specialtyAtAcceptance||o.specialty||o.area||'Especialidade não informada';
  const technician=o.assignee||o.technician||'Técnico não identificado';
  return 'Técnico: '+technician+'\nMáquina nº '+number+'\nEspecialidade: '+specialty;
 });
}
function rvtecRenderAttendanceMachineNumber(){
 const el=$('rvtecAttendanceMachineNames');if(!el)return;
 const items=rvtecAttendanceMachineItems();
 if(!items.length){el.textContent='Nenhuma máquina em atendimento';rvtecAttendanceNumberIndex=0;return;}
 rvtecAttendanceNumberIndex=rvtecAttendanceNumberIndex%items.length;
 el.textContent=items[rvtecAttendanceNumberIndex];
}
function rvtecRotateAttendanceMachineNumber(){
 const items=rvtecAttendanceMachineItems();
 if(items.length>1)rvtecAttendanceNumberIndex=(rvtecAttendanceNumberIndex+1)%items.length;
 rvtecRenderAttendanceMachineNumber();
}
let rvtecSelectedMachineId",a)
if a<0 or b<0: raise SystemExit("Funções do cartão Atendimento não encontradas")
new2=r"""let rvtecAttendanceNumberIndex=0;
function rvtecAttendanceMachineItems(){
 return (db.machines||[]).filter(m=>rvtecMachineState(m.id).key==='yellow').map(m=>{
  const order=rvtecStartedOrderForMachine(m.id)||(db.orders||[]).find(o=>String(o.machine)===String(m.id)&&o.status!=='Concluída'&&o.status!=='Cancelada');
  const stop=(db.stops||[]).find(st=>String(st.machine)===String(m.id)&&!st.end);
  const raw=String(m.code||m.name||'').trim(),match=raw.match(/\d+/),number=match?match[0]:raw||'—';
  const specialty=order?.specialty||order?.specialtyAtAcceptance||stop?.specialty||'Especialidade não informada';
  const technician=order?.technician||order?.assignee||'Técnico não identificado';
  return 'Técnico: '+technician+'\nMáquina nº '+number+'\nEspecialidade: '+specialty;
 });
}
function rvtecRenderAttendanceMachineNumber(){
 const el=$('rvtecAttendanceMachineNames');if(!el)return;
 const items=rvtecAttendanceMachineItems();
 if(!items.length){el.textContent='Nenhuma máquina em atendimento';rvtecAttendanceNumberIndex=0;return;}
 rvtecAttendanceNumberIndex=rvtecAttendanceNumberIndex%items.length;
 el.textContent=items[rvtecAttendanceNumberIndex];
}
function rvtecRotateAttendanceMachineNumber(){
 const items=rvtecAttendanceMachineItems();
 if(items.length>1)rvtecAttendanceNumberIndex=(rvtecAttendanceNumberIndex+1)%items.length;
 rvtecRenderAttendanceMachineNumber();
}"""
s=s[:a]+new2+s[b:]

# Make multi-line machine/specialty text render correctly and remove the white decorative corner from the red KPI.
style=r"""
<style id="rvtec-dashboard-card-content-fix">
#rvtecStoppedMachinesCard:after{display:none!important;content:none!important}
#rvtecStoppedMachinesCard.rvtec-order-alert:after{display:none!important;content:none!important}
#rvtecStoppedMachinesCard .rvtec-stopped-machine-name{white-space:pre-line!important;overflow-wrap:anywhere!important}
#rvtecStoppedMachinesCard.rvtec-order-alert .rvtec-stopped-machine-name{display:block!important;color:#fff!important;font-size:13px!important;line-height:1.3!important;font-weight:900!important;border-top:1px solid rgba(255,255,255,.65)!important;padding-top:7px!important;margin-top:7px!important}
#rvtecAttendanceMachinesCard:after{display:none!important;content:none!important}
#rvtecAttendanceMachinesCard .rvtec-stopped-machine-name{white-space:pre-line!important;overflow-wrap:anywhere!important}
#rvtecAttendanceMachinesCard.attendance-active .rvtec-stopped-machine-name{display:block!important;color:#684900!important;font-size:12px!important;line-height:1.3!important;font-weight:850!important}
</style>
"""
if 'id="rvtec-dashboard-card-content-fix"' not in s:
    pos=s.lower().rfind("
<style id="rvtec-dashboard-red-static">
#rvtecStoppedMachinesCard,#rvtecStoppedMachinesCard.rvtec-order-alert,
.rvtec-stop-card.rvtec-stop-red,.rvtec-machine-tile.rvtec-state-red{
 animation:none!important;filter:none!important;transition:none!important;
}
#rvtecStoppedMachinesCard.rvtec-order-alert{background:#c62828!important;color:#fff!important}
</style>
</body>")
    if pos<0: s=s.rstrip()+"\n"+style
    else: s=s[:pos]+style+"\n"+s[pos:]
p.write_text(s,encoding="utf-8")
print("OK: OS aberta exibe máquina e especialidade no cartão vermelho; atendimento exibe técnico, máquina e especialidade; removido detalhe branco.")
