from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
old1="""function rvtecUpdateDashboardOrderAlert(){
 const card=$('rvtecStoppedMachinesCard'),nameEl=$('rvtecStoppedMachineName');
 if(!card||!nameEl||!db)return;
 const numbers=rvtecStoppedMachineNumbers();
 card.classList.toggle('rvtec-order-alert',numbers.length>0);
 if(!numbers.length){nameEl.textContent='';rvtecStoppedNumberIndex=0;return;}
 rvtecStoppedNumberIndex=rvtecStoppedNumberIndex%numbers.length;
 nameEl.textContent='🔴 MÁQUINA Nº '+numbers[rvtecStoppedNumberIndex];
}
function rvtecRotateDashboardOrderAlert(){
 const numbers=rvtecStoppedMachineNumbers();
 if(numbers.length>1)rvtecStoppedNumberIndex=(rvtecStoppedNumberIndex+1)%numbers.length;
 rvtecUpdateDashboardOrderAlert();
}"""
new1=r"""function rvtecStoppedCardItems(){
 const items=[];const seen=new Set();
 (db.stops||[]).filter(st=>!st.end&&!rvtecStartedOrderForMachine(st.machine)).forEach(st=>{
  const key=String(st.machine);if(seen.has(key))return;seen.add(key);
  const m=(db.machines||[]).find(x=>String(x.id)===key);
  const order=(db.orders||[]).find(o=>String(o.machine)===key&&o.status!=='Concluída'&&o.status!=='Cancelada');
  const raw=String(m?.code||m?.name||mname(st.machine)).trim(),match=raw.match(/\d+/);
  const number=match?match[0]:raw||'—';
  const specialty=st.specialty||order?.specialty||'Especialidade não informada';
  items.push('Máquina nº '+number+'\nEspecialidade: '+specialty);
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
old2="""let rvtecAttendanceNumberIndex=0;
function rvtecAttendanceMachineNumbers(){
 const list=(db.machines||[]).filter(m=>rvtecMachineState(m.id).key==='yellow');
 return list.map(m=>{const raw=String(m.code||'').trim()||String(m.name||'').trim();const match=raw.match(/\\d+/);return match?match[0]:raw||'Sem número';});
}
function rvtecRenderAttendanceMachineNumber(){
 const el=$('rvtecAttendanceMachineNames');if(!el)return;
 const numbers=rvtecAttendanceMachineNumbers();
 if(!numbers.length){el.textContent='Nenhuma máquina em atendimento';rvtecAttendanceNumberIndex=0;return;}
 rvtecAttendanceNumberIndex=rvtecAttendanceNumberIndex%numbers.length;
 el.textContent='Máquina nº '+numbers[rvtecAttendanceNumberIndex];
}
function rvtecRotateAttendanceMachineNumber(){
 const numbers=rvtecAttendanceMachineNumbers();
 if(numbers.length>1)rvtecAttendanceNumberIndex=(rvtecAttendanceNumberIndex+1)%numbers.length;
 rvtecRenderAttendanceMachineNumber();
}"""
new2=r"""let rvtecAttendanceNumberIndex=0;
function rvtecAttendanceMachineItems(){
 return (db.machines||[]).filter(m=>rvtecMachineState(m.id).key==='yellow').map(m=>{
  const order=rvtecStartedOrderForMachine(m.id)||(db.orders||[]).find(o=>String(o.machine)===String(m.id)&&o.status!=='Concluída'&&o.status!=='Cancelada');
  const stop=(db.stops||[]).find(st=>String(st.machine)===String(m.id)&&!st.end);
  const raw=String(m.code||m.name||'').trim(),match=raw.match(/\d+/),number=match?match[0]:raw||'—';
  const specialty=order?.specialty||order?.specialtyAtAcceptance||stop?.specialty||'Especialidade não informada';
  const technician=order?.technician||order?.assignee||order?.apontamentos?.find(a=>a.status==='parcial')?.technician||'Técnico não identificado';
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
if old1 not in s: raise SystemExit("Original Em manutenção não encontrado")
if old2 not in s: raise SystemExit("Original Atendimento não encontrado")
s=s.replace(old1,new1).replace(old2,new2)
s=s.replace("#inicio .rvtec-stopped-machine-name{display:block!important;margin-top:6px!important;","#inicio .rvtec-stopped-machine-name{display:block!important;white-space:pre-line!important;margin-top:6px!important;")
p.write_text(s,encoding="utf-8")
print("OK: cartão vermelho fixo com número e especialidade; atendimento com técnico, máquina e especialidade.")
