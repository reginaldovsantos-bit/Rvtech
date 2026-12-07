from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
if 'rvtec-home-maintenance-workflow-js' in s:
 print('Painel de manutenção rápida já aplicado'); raise SystemExit(0)
old="""<div class="panel"><h3>Acesso rápido</h3><div class="actions"><button class="primary" onclick="tab('paradas')">＋ Registrar parada</button><button class="secondary" onclick="tab('ordens')">＋ Nova ordem</button><button class="secondary" onclick="tab('maquinas')">＋ Cadastrar máquina</button></div></div>"""
new="""<div class="panel" id="rvtecHomeQuickAccess"><h3>Acesso rápido</h3><div class="actions"><button class="primary" type="button" onclick="rvtecToggleHomeMaintenance()">＋ Iniciar manutenção</button><button class="secondary" onclick="tab('paradas')">＋ Registrar parada</button><button class="secondary" onclick="tab('ordens')">＋ Nova ordem</button><button class="secondary" onclick="tab('maquinas')">＋ Cadastrar máquina</button></div><div id="rvtecHomeMaintenancePanel" style="display:none;margin-top:14px"><h3>Iniciar / acompanhar manutenção</h3><div class="formgrid"><div><label>Nome ou código do técnico *</label><input id="rvtecHomeTechnician" placeholder="Nome cadastrado ou código"></div><div><label>Selecionar OS aberta *</label><select id="rvtecHomeOrder"><option value="">Selecione uma OS</option></select></div></div><div class="actions"><button class="primary" type="button" onclick="rvtecHomeStartMaintenance()">INICIAR MANUTENÇÃO</button></div><div id="rvtecHomeActiveWork"></div></div></div>"""
if old not in s: raise SystemExit('Bloco Acesso rápido não encontrado')
 s=s.replace("""class="stat dashboard-link" role="button" tabindex="0" onclick="tab('ordens')" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();tab('ordens')}""",'class="stat"',1)
 s=s.replace("""class="stat dashboard-link" role="button" tabindex="0" onclick="tab('maquinas')" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();tab('maquinas')}""",'class="stat"',1)
s=s.replace('class="stat dashboard-link" role="button" tabindex="0" onclick="tab(\\'maquinas\\')" onkeydown="if(event.key===\\'Enter\\'||event.key===\\' \\'){event.preventDefault();tab(\\'maquinas\\')}"','class="stat"',1)
addon=r"""
<style id="rvtec-home-maintenance-workflow">#rvtecStoppedMachinesCard,#rvtecAttendanceMachinesCard{cursor:default!important;pointer-events:none!important;animation:none!important;filter:none!important}#rvtecStoppedMachinesCard{background:#c62828!important;border:2px solid #8f1515!important;color:#fff!important}#rvtecStoppedMachinesCard span,#rvtecStoppedMachinesCard strong,#rvtecStoppedMachineName{color:#fff!important}#rvtecStoppedMachinesCard:after{display:none!important}#rvtecAttendanceMachinesCard{background:#f4c52e!important;border:2px solid #bd9000!important;color:#463500!important;animation:none!important}#rvtecAttendanceMachinesCard span,#rvtecAttendanceMachinesCard strong,#rvtecAttendanceMachineNames{color:#463500!important}#rvtecAttendanceMachinesCard:after{display:none!important}#rvtecStoppedMachineName,#rvtecAttendanceMachineNames{font-size:13px!important;line-height:1.35!important;max-height:66px!important;overflow:auto!important;white-space:normal!important}.rvtec-home-active-card{border:1px solid #cbd5e1;border-radius:12px;padding:12px;margin-top:12px;background:rgba(255,255,255,.72)}.rvtec-home-active-card h4{margin:0 0 6px;color:#163451}.rvtec-home-active-card label{display:block;margin-top:8px}.rvtec-home-active-card textarea{width:100%;box-sizing:border-box}.rvtec-home-task{padding:7px 0;border-top:1px solid #dbe3ec;font-size:13px}</style>
<script id="rvtec-home-maintenance-workflow-js">
(function(){
 const $=id=>document.getElementById(id), escv=v=>typeof esc==='function'?esc(String(v??'')):String(v??'');
 function num(m){return typeof rvtecMachineNumber==='function'?rvtecMachineNumber(m):String(m.code||m.name||m.id||'—');}
 function spec(o,m,st){return o?.specialty||st?.specialty||m?.specialty||'Não definida';}
 function orderFor(m){return (db.orders||[]).find(o=>String(o.machine)===String(m.id)&&o.status!=='Concluída'&&(o.startedAt||o.status==='Em atendimento'||o.acknowledgedAt));}
 window.rvtecRenderDashboardMachineCards=function(){
  const red=$('rvtecStoppedMachineName'),yellow=$('rvtecAttendanceMachineNames');if(!red||!yellow)return;
  const machines=db.machines||[],reds=machines.filter(m=>rvtecMachineState(m.id).key==='red'),yellows=machines.filter(m=>rvtecMachineState(m.id).key==='yellow');
  red.innerHTML=reds.length?reds.map(m=>{const st=(db.stops||[]).find(x=>String(x.machine)===String(m.id)&&!x.end),o=(db.orders||[]).find(x=>String(x.machine)===String(m.id)&&x.status!=='Concluída');return '<div>Máq. '+escv(num(m))+' • '+escv(spec(o,m,st))+'</div>';}).join(''):'Nenhuma máquina parada';
  yellow.innerHTML=yellows.length?yellows.map(m=>{const o=orderFor(m),st=(db.stops||[]).find(x=>String(x.machine)===String(m.id)&&!x.end);return '<div>'+escv(o?.technician||o?.assignee||st?.owner||'Técnico não informado')+' • Máq. '+escv(num(m))+' • '+escv(spec(o,m,st))+'</div>';}).join(''):'Nenhuma máquina em atendimento';
  ['rvtecStoppedMachinesCard','rvtecAttendanceMachinesCard'].forEach(id=>{const e=$(id);if(e){e.removeAttribute('role');e.removeAttribute('tabindex');e.removeAttribute('onclick');e.removeAttribute('onkeydown');e.classList.remove('dashboard-link');}});
 };
 window.rvtecToggleHomeMaintenance=function(){const p=$('rvtecHomeMaintenancePanel');if(!p)return;p.style.display=p.style.display==='none'?'block':'none';rvtecRenderHomeMaintenance();};
 window.rvtecRenderHomeMaintenance=function(){
  const sel=$('rvtecHomeOrder'),box=$('rvtecHomeActiveWork');if(!sel||!box||!window.db)return;
  const open=(db.orders||[]).filter(o=>o.status!=='Concluída'),prev=sel.value;
  sel.innerHTML='<option value="">Selecione uma OS</option>'+open.map(o=>'<option value="'+escv(o.id)+'">OS #'+escv(String(o.id).slice(-5))+' • '+escv(mname(o.machine))+' • '+escv(o.specialty||'Não definida')+' • '+escv(o.status)+'</option>').join('');
  if(open.some(o=>String(o.id)===String(prev)))sel.value=prev;
  const running=open.filter(o=>o.startedAt||o.status==='Em atendimento');
  box.innerHTML=running.length?running.map(o=>{
   const tasks=o.apontamentos||[],id=escv(o.id);
   return '<div class="rvtec-home-active-card"><h4>OS #'+escv(String(o.id).slice(-5))+' • '+escv(mname(o.machine))+'</h4><div class="muted">'+escv(o.technician||o.assignee||'Técnico não informado')+' • '+escv(o.specialty||'Não definida')+' • Em atendimento</div>'+
   (tasks.length?'<b>Tarefas registradas</b>'+tasks.map(t=>'<div class="rvtec-home-task">'+new Date(t.start||t.updatedAt||Date.now()).toLocaleString('pt-BR')+' • '+escv(t.solution||t.task||'Tarefa registrada')+'</div>').join(''):'')+
   '<label>Registrar outra tarefa</label><textarea id="rvtecHomeTask_'+id+'" rows="2" placeholder="Descreva a tarefa realizada"></textarea><div class="actions"><button class="secondary" onclick="rvtecHomeAddTask(\\''+id+'\\')">REGISTRAR TAREFA</button></div>'+
   '<label>Serviço final / solução para encerrar *</label><textarea id="rvtecHomeSolution_'+id+'" rows="2" placeholder="Descreva o que foi feito e o resultado"></textarea><div class="actions"><button class="primary" onclick="rvtecHomeCloseOrder(\\''+id+'\\')">ENCERRAR OS</button></div></div>';
  }).join(''):'<div class="muted">Nenhum atendimento iniciado nesta tela.</div>';
 };
 window.rvtecHomeStartMaintenance=function(){
  if(!canEditData())return alert('Seu perfil não tem permissão para iniciar manutenção.');
  const typed=$('rvtecHomeTechnician')?.value.trim()||'',id=$('rvtecHomeOrder')?.value||'';if(!typed||!id)return alert('Informe o nome ou código do técnico e selecione a OS.');
  const staff=(db.staff||[]).find(s=>String(s.id)===typed||String(s.code||'').toLowerCase()===typed.toLowerCase()||String(s.name||'').trim().toLowerCase()===typed.toLowerCase());
  if(!staff)return alert('Técnico não encontrado. Use o nome ou código cadastrado em Responsáveis.');
  const o=(db.orders||[]).find(x=>String(x.id)===String(id));if(!o||o.status==='Concluída')return alert('Selecione uma OS aberta.');if(o.startedAt)return alert('Esta OS já possui atendimento iniciado por '+(o.technician||o.assignee||'outro técnico')+'.');
  const now=new Date().toISOString();o.technician=staff.name;o.assignee=staff.name;o.acknowledgedAt=o.acknowledgedAt||now;o.acceptedAtOriginal=o.acceptedAtOriginal||o.acknowledgedAt;o.startedAt=now;o.serviceStartAt=now;o.status='Em atendimento';o.apontamentos=o.apontamentos||[];
  rvtecOrderLog(o,'Atendimento iniciado no Acesso rápido','Técnico: '+staff.name+' • '+(staff.role||'Função não informada')+' • '+new Date(now).toLocaleString('pt-BR'));
  save();rvtecRenderOrders();render();rvtecRenderHomeMaintenance();alert('Manutenção iniciada para '+staff.name+'.');
 };
 window.rvtecHomeAddTask=function(id){
  const o=(db.orders||[]).find(x=>String(x.id)===String(id));if(!o||o.status==='Concluída')return;const field=$('rvtecHomeTask_'+id),task=field?.value.trim()||'';if(!task)return alert('Descreva a tarefa antes de registrar.');
  const now=new Date().toISOString();o.apontamentos=o.apontamentos||[];o.apontamentos.push({id:'home-task-'+Date.now(),technician:o.technician||o.assignee||'',start:now,end:now,solution:task,task,status:'concluido',updatedAt:now,source:'acesso_rapido'});
  rvtecOrderLog(o,'Tarefa adicional registrada',(o.technician||o.assignee||'Técnico')+' • '+task);save();rvtecRenderHomeMaintenance();
 };
 window.rvtecHomeCloseOrder=function(id){
  const o=(db.orders||[]).find(x=>String(x.id)===String(id));if(!o||o.status==='Concluída')return;if(!canEditData())return alert('Seu perfil não tem permissão para encerrar OS.');
  const solution=$('rvtecHomeSolution_'+id)?.value.trim()||'';if(!solution)return alert('Informe o serviço final / solução antes de encerrar.');if(!confirm('Confirma o encerramento da OS e a liberação da máquina?'))return;
  const now=new Date().toISOString(),start=o.startedAt||o.serviceStartAt||o.created||now,tech=o.technician||o.assignee||'Técnico';o.solution=solution;o.workDone=solution;o.finished=now;o.serviceEndAt=now;o.returnedAt=now;o.serviceMinutes=Math.max(0,Math.round((new Date(now)-new Date(start))/60000));o.status='Concluída';
  const st=(db.stops||[]).find(x=>String(x.id)===String(o.stopId)&&!x.end)||(db.stops||[]).find(x=>String(x.orderId)===String(o.id)&&!x.end);if(st){st.end=now;st.status='Finalizada';st.solution=solution;st.orderId=o.id;o.downtimeEndAt=now;o.downtimeMinutes=Math.max(0,Math.round((new Date(now)-new Date(o.downtimeStartAt||st.start))/60000));}
  o.apontamentos=o.apontamentos||[];o.apontamentos.push({id:'home-close-'+Date.now(),technician:tech,start,end:now,solution,status:'concluido',updatedAt:now,source:'acesso_rapido'});rvtecOrderLog(o,'OS encerrada no Acesso rápido','Técnico: '+tech+' • Solução: '+solution+' • Atendimento: '+o.serviceMinutes+' min');
  save();rvtecRenderOrders();render();rvtecRenderHomeMaintenance();alert('OS encerrada. Histórico e indicadores atualizados.');
 };
 const base=window.render;if(typeof base==='function'&&!window.rvtecHomeRenderWrapped){window.render=function(){const r=base.apply(this,arguments);try{rvtecRenderDashboardMachineCards();rvtecRenderHomeMaintenance();}catch(e){console.warn(e);}return r;};window.rvtecHomeRenderWrapped=true;}
 document.addEventListener('DOMContentLoaded',function(){rvtecRenderDashboardMachineCards();rvtecRenderHomeMaintenance();});
})();
</script>
"""
pos=s.rfind('</body>')
if pos<0: raise SystemExit('body ausente')
s=s[:pos]+addon+'\\n'+s[pos:]
p.write_text(s,encoding='utf-8')
print('OK: início, tarefas adicionais, encerramento e cartões estáticos aplicados')
