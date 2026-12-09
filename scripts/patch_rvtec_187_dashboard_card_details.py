from pathlib import Path
import re

p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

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
 const items=[];const seen=new Set();
 const add=(machineId,specialty)=>{
  const key=String(machineId);if(!key||seen.has(key))return;
  const active=(db.orders||[]).find(o=>String(o.machine)===key&&!!o.startedAt&&o.status!=='Concluída'&&o.status!=='Cancelada');
  if(active)return;
  const m=(db.machines||[]).find(x=>String(x.id)===key);
  const raw=String(m?.code||m?.name||mname(machineId)).trim(),match=raw.match(/\d+/);
  const number=match?match[0]:raw||'—';
  const order=(db.orders||[]).find(o=>String(o.machine)===key&&o.status!=='Concluída'&&o.status!=='Cancelada');
  const stop=(db.stops||[]).find(st=>String(st.machine)===key&&!st.end);
  const spec=specialty||order?.specialty||stop?.specialty||'Especialidade não informada';
  seen.add(key);items.push('Máquina nº '+number+'\nEspecialidade: '+spec);
 };
 (db.orders||[]).filter(o=>o.status!=='Concluída'&&o.status!=='Cancelada'&&!o.startedAt).forEach(o=>add(o.machine,o.specialty));
 (db.stops||[]).filter(st=>!st.end).forEach(st=>add(st.machine,st.specialty));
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
a=s.find("let rvtecAttendanceNumberIndex=0;")
b=s.find("\n\nlet rvtecSelectedMachineId",a)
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
    pos=s.lower().rfind("</body>")
    if pos<0: s=s.rstrip()+"\n"+style
    else: s=s[:pos]+style+"\n"+s[pos:]
p.write_text(s,encoding="utf-8")
print("OK: OS aberta exibe máquina e especialidade no cartão vermelho; atendimento exibe técnico, máquina e especialidade; removido detalhe branco.")
