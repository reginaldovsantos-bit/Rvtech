#!/usr/bin/env python3
"""Correções profundas e idempotentes da tela inicial RVTEC 1.8.7."""
from pathlib import Path
import re, sys
path=Path(sys.argv[1] if len(sys.argv)>1 else "app/src/main/assets/index.html")
html=path.read_text(encoding="utf-8")
end=re.search(r"(?is)</body>\s*</html>",html)
if end: html=html[:end.end()]+"\n"

def replace_function(source,name,arg,new):
    pattern=re.compile(r"function "+re.escape(name)+r"\("+re.escape(arg)+r"\)\s*\{.*?\n\}",re.S)
    result,count=pattern.subn(lambda _:new,source,count=1)
    if count!=1: raise SystemExit("Função não localizada unicamente: "+name)
    return result

entry="""function rvtecHomeMaintenanceEntryOpen(){
 const machines=(db&&Array.isArray(db.machines))?db.machines:[];
 if(!machines.length){alert('Nenhuma máquina cadastrada. Cadastre uma máquina no módulo Máquinas.');return;}
 if(machines.length===1){rvtecOpenMachineApontamento(String(machines[0].id));return;}
 const choices=machines.map((m,i)=>(i+1)+'. '+rvtecMachineNumber(m)+' — '+(m.name||'Máquina sem nome')).join('\\\\n');
 const answer=prompt('Escolha a máquina para iniciar ou acompanhar a manutenção:\\\\n\\\\n'+choices+'\\\\n\\\\nDigite o número da opção:');
 if(answer===null)return;
 const index=Number(String(answer).trim())-1;
 if(!Number.isInteger(index)||index<0||index>=machines.length){alert('Opção inválida.');return;}
 rvtecOpenMachineApontamento(String(machines[index].id));
}"""
html=replace_function(html,"rvtecHomeMaintenanceEntryOpen","",entry)

# Troca a montagem dos cartões por concatenação segura (sem template literal aninhado).
grid_pattern=re.compile(r"grid\.innerHTML=machines\.map\(m=>\{.*?\}\)\.join\(''\)\|\|'<div class=\"empty\">Cadastre uma máquina para visualizar o painel\.</div>';")
grid_new="""grid.innerHTML=machines.map(m=>{
 const st=rvtecMachineState(m.id);counts[st.key]=(counts[st.key]||0)+1;
 const number=esc(rvtecMachineNumber(m)),name=esc(m.name||'Máquina sem nome');
 const specialty=esc(m.specialty||m.area||m.sector||'Especialidade não definida');
 return '<button type="button" class="rvtec-machine-tile rvtec-state-'+st.key+'" onclick="rvtecOpenMachineDetails('+JSON.stringify(String(m.id))+')" aria-label="Máquina '+number+', '+name+', '+specialty+'. Abrir indicadores e histórico"><strong>'+number+'</strong><span class="rvtec-machine-name">'+name+'</span><small class="rvtec-machine-specialty">'+specialty+'</small></button>';
}).join('')||'<div class="empty">Cadastre uma máquina para visualizar o painel.</div>';"""
html,count=grid_pattern.subn(lambda _:grid_new,html,count=1)
if count!=1 and 'class="rvtec-machine-name"' not in html: raise SystemExit("Montagem dos cartões de máquinas não localizada.")

start="""function rvtecOpenMachineApontamento(machineId){
 if(!canEditData())return alert('Seu perfil não tem permissão para abrir apontamento.');
 const machine=(db.machines||[]).find(m=>String(m.id)===String(machineId));if(!machine)return;
 const stop=(db.stops||[]).find(x=>String(x.machine)===String(machineId)&&!x.end);
 let order=(db.orders||[]).find(o=>String(o.machine)===String(machineId)&&o.status!=='Concluída'&&o.status!=='Cancelada');
 if(!order&&stop)order=(db.orders||[]).find(o=>String(o.stopId)===String(stop.id)&&o.status!=='Concluída'&&o.status!=='Cancelada');
 if(order){
  if(stop&&!order.stopId){order.stopId=stop.id;stop.orderId=order.id;order.machineStopped=true;}
  if(stop&&String(order.stopId)===String(stop.id))stop.orderId=order.id;
  save();
 }else{
  const now=new Date().toISOString();
  order={id:Date.now(),machine:machine.id,stopId:stop?stop.id:null,priority:stop?'Alta':'Normal',requester:userProfile?.name||cloudUser?.email||'',area:machine.sector||'Não definida',specialty:stop?.specialty||machine.specialty||machine.area||machine.sector||'Não definida',desc:stop?'Atendimento da parada: '+(stop.cause||'Falha informada'):'Atendimento técnico iniciado pela máquina',status:'Aberta',created:now,shift:rvtecShiftAt(now),acknowledgedAt:null,assignee:null,technician:null,startedAt:null,finished:null,history:[]};
  rvtecOrderLog(order,'OS criada pela tela inicial',stop?'Vinculada à parada existente.':'Atendimento iniciado pela seleção da máquina.');
  db.orders.unshift(order);if(stop)stop.orderId=order.id;save();
 }
 window.rvtecSelectedApontamentoOrder=order.id;tab('apontamentos');
 setTimeout(()=>{const card=$('rvtec-ap-'+order.id);if(card){card.scrollIntoView({behavior:'smooth',block:'start'});card.classList.remove('rvtec-os-alert');}},80);
}"""
html=replace_function(html,"rvtecOpenMachineApontamento","machineId",start)

create="""function rvtecCreateOrderFromStop(stopId){
 const stop=(db.stops||[]).find(x=>String(x.id)===String(stopId));if(!stop)return;
 const existing=(db.orders||[]).find(o=>o.status!=='Concluída'&&o.status!=='Cancelada'&&(String(o.stopId)===String(stop.id)||String(o.machine)===String(stop.machine)));
 if(existing){existing.stopId=existing.stopId||stop.id;stop.orderId=existing.id;save();alert('A parada foi vinculada à OS existente #'+String(existing.id).slice(-5)+'.');return;}
 const created=new Date().toISOString(),shift=stop.shift||rvtecShiftAt(created);
 const o={id:Date.now(),stopId:stop.id,machine:stop.machine,specialty:stop.specialty||$('orderSpecialty')?.value||'Não definida',priority:'Alta',requester:stop.owner||'',area:'Não definida',desc:'Atendimento da parada: '+(stop.cause||'Falha informada'),status:'Aberta',created,shift,escalationMinutes:15,acknowledgedAt:null,assignee:null,startedAt:null,finished:null,diagnosis:'',parts:'',workDone:'',history:[]};
 rvtecOrderLog(o,'OS criada a partir da parada','Parada #'+String(stop.id).slice(-5)+'; ocorrência vinculada.');
 db.orders.unshift(o);stop.orderId=o.id;save();tab('ordens');
}"""
html=replace_function(html,"rvtecCreateOrderFromStop","stopId",create)

css="""<style id="rvtec-home-deep-fix">
#inicio>.grid{grid-auto-rows:1fr;align-items:stretch}
#inicio>.grid>.stat{box-sizing:border-box;min-width:0;min-height:116px;height:100%;margin:0;display:flex;flex-direction:column;justify-content:space-between;gap:8px;padding:14px}
#inicio>.grid>.stat>span{display:block;line-height:1.25;min-height:32px}
#rvtecStoppedMachinesCard,#rvtecStoppedMachinesCard.rvtec-order-alert{background:#c62828!important;border:2px solid #8f1515!important;color:#fff!important;animation:none!important;filter:none!important;opacity:1!important}
#rvtecStoppedMachinesCard *,.rvtec-machine-tile.rvtec-state-red,.rvtec-machine-tile.rvtec-state-red *,.rvtec-os-alert,.rvtec-os-alert *,nav button.rvtec-machine-stopped{animation:none!important;filter:none!important;opacity:1!important}
#rvtecAttendanceMachinesCard{background:#f2c230!important;border:2px solid #bd8b00!important;color:#302400!important;animation:none!important}
#rvtecMachinesOperatingCard{background:#16834b!important;border:2px solid #0d6337!important;color:#fff!important;animation:none!important}
.rvtec-machine-tile{box-sizing:border-box;min-height:116px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;padding:12px}
.rvtec-machine-tile .rvtec-machine-name,.rvtec-machine-tile .rvtec-machine-specialty{display:block!important;white-space:normal!important;overflow-wrap:anywhere;text-align:center;line-height:1.2}
.rvtec-machine-tile .rvtec-machine-name{font-weight:800}.rvtec-machine-tile .rvtec-machine-specialty{font-size:12px;opacity:.9}
.rvtec-machine-tile.rvtec-state-red{background:#c62828!important;color:#fff!important}
.rvtec-machine-tile.rvtec-state-yellow{background:#f2c230!important;color:#302400!important}
.rvtec-machine-tile.rvtec-state-green{background:#16834b!important;color:#fff!important}
</style>"""
html=re.sub(r'<style id="rvtec-home-deep-fix">.*?</style>','',html,flags=re.S)
head=html.lower().find("</head>")
if head<0: raise SystemExit("Fechamento do head ausente.")
html=html[:head]+css+"\n"+html[head:]
assert 'function rvtecHomeMaintenanceEntryOpen' in html and 'prompt(' in html
assert 'class="rvtec-machine-name"' in html
assert "o.status!=='Cancelada'" in html and "o.status!=='Concluída'" in html
assert 'rvtec-home-deep-fix' in html
assert re.search(r'</body>\s*</html>\s*$',html,re.I)
path.write_text(html,encoding="utf-8")
print("OK: tela inicial, cartões, deduplicação de OS, cores fixas e HTML limpo.")
