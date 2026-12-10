from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
if 'id="rvtec-machine-detail-modal"' in s:
    print("Detalhe de máquina já instalado")
    raise SystemExit(0)
style = """
<style id="rvtec-machine-card-fix">
#homeMachineStatusList.rvtec-machine-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.rvtec-home-machine-card{min-height:78px;border:3px solid #fff;border-radius:13px;padding:12px 8px;font-size:20px;font-weight:900;text-align:center;cursor:pointer;box-shadow:0 3px 10px #10283f20;touch-action:manipulation}
.rvtec-home-machine-card:focus{outline:3px solid #1877b9;outline-offset:2px}
.rvtec-home-machine-card.running{background:#16834d;color:#fff}
.rvtec-home-machine-card.service{background:#f2c230;color:#382900}
.rvtec-home-machine-card.stopped{background:#c62828;color:#fff}
#rvtec-machine-detail-modal{position:fixed;inset:0;z-index:99999;background:#071827b8;display:none;align-items:center;justify-content:center;padding:16px}
#rvtec-machine-detail-modal.open{display:flex}
#rvtec-machine-detail-modal .rvtec-machine-detail-box{background:var(--card,#fff);color:var(--text,#172635);width:min(100%,560px);max-height:85vh;overflow:auto;border-radius:16px;padding:18px;box-shadow:0 12px 40px #0005}
#rvtec-machine-detail-modal h3{margin:0 0 12px}
#rvtec-machine-detail-modal .rvtec-detail-stat{padding:10px;border:1px solid var(--line,#ddd);border-radius:10px;margin:8px 0}
@media(max-width:360px){#homeMachineStatusList.rvtec-machine-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}.rvtec-home-machine-card{font-size:17px;padding:10px 5px}}
</style>
"""
modal = """
<div id="rvtec-machine-detail-modal" aria-hidden="true">
 <div class="rvtec-machine-detail-box" role="dialog" aria-modal="true" aria-labelledby="rvtecMachineDetailTitle">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:12px">
   <h3 id="rvtecMachineDetailTitle">Ficha da máquina</h3>
   <button type="button" class="secondary" onclick="rvtecCloseMachineDetail()">Fechar</button>
  </div>
  <div id="rvtecMachineDetailContent"></div>
 </div>
</div>
"""
js = """
<script id="rvtec-machine-card-click-fix">
(function(){
 function escText(v){return String(v==null?'':v).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
 function machineName(id){const m=(db.machines||[]).find(x=>String(x.id)===String(id));return m?.name||('Máquina '+id);}
 window.rvtecCloseMachineDetail=function(){const x=document.getElementById('rvtec-machine-detail-modal');if(x){x.classList.remove('open');x.setAttribute('aria-hidden','true');}};
 window.rvtecOpenMachineDetail=function(id){
  const m=(db.machines||[]).find(x=>String(x.id)===String(id));if(!m)return;
  const stops=(db.stops||[]).filter(x=>String(x.machine)===String(id)).sort((a,b)=>new Date(b.start||0)-new Date(a.start||0));
  const orders=(db.orders||[]).filter(x=>String(x.machine)===String(id)).sort((a,b)=>new Date(b.startedAt||b.createdAt||0)-new Date(a.startedAt||a.createdAt||0));
  const diags=(db.diagnostics||[]).filter(x=>String(x.machine)===String(id)).sort((a,b)=>new Date(b.date||0)-new Date(a.date||0));
  const open=stops.some(x=>!x.end),active=orders.some(x=>x.status!=='Concluída'&&x.startedAt);
  const status=open?'PARADA':active?'EM ATENDIMENTO':'EM OPERAÇÃO';
  const content=document.getElementById('rvtecMachineDetailContent');
  content.innerHTML='<div class="rvtec-detail-stat"><b>Situação:</b> '+status+'<br><b>Setor:</b> '+escText(m.sector||'Não informado')+'<br><b>Patrimônio:</b> '+escText(m.code||'Não informado')+'<br><b>Responsável:</b> '+escText(m.owner||'Não informado')+'<br><b>Produção:</b> '+escText(m.kgH||0)+' kg/h</div>'+
   '<div class="rvtec-detail-stat"><b>Indicadores</b><br>Paradas registradas: '+stops.length+'<br>Ordens registradas: '+orders.length+'<br>Diagnósticos: '+diags.length+'</div>'+
   '<h4>Histórico de paradas</h4>'+(stops.length?stops.slice(0,10).map(x=>'<div class="rvtec-detail-stat"><b>'+escText(x.cause||'Parada')+'</b><br>'+escText(x.specialty||'Especialidade não informada')+' · '+new Date(x.start).toLocaleString('pt-BR')+'<br>Status: '+(x.end?'Finalizada':'Aberta')+'</div>').join(''):'<p class="muted">Sem paradas registradas.</p>')+
   '<h4>Histórico de ordens</h4>'+(orders.length?orders.slice(0,10).map(x=>'<div class="rvtec-detail-stat"><b>OS '+escText(x.id)+'</b><br>'+escText(x.desc||x.description||'Sem descrição')+'<br>Status: '+escText(x.status||'Não informado')+'</div>').join(''):'<p class="muted">Sem ordens registradas.</p>')+
   '<h4>Diagnósticos</h4>'+(diags.length?diags.slice(0,10).map(x=>'<div class="rvtec-detail-stat"><b>'+escText(x.part||'Componente')+'</b><br>'+escText(x.symptom||'')+'<br>'+escText(x.cause||'')+'</div>').join(''):'<p class="muted">Sem diagnósticos registrados.</p>');
  const modal=document.getElementById('rvtec-machine-detail-modal');modal.classList.add('open');modal.setAttribute('aria-hidden','false');
 };
 window.rvtecRenderHomeMachineCards=function(){
  const box=document.getElementById('homeMachineStatusList');if(!box||!Array.isArray(db.machines))return;
  box.classList.add('rvtec-machine-grid');
  box.innerHTML=db.machines.map(m=>{
   const stopped=(db.stops||[]).some(x=>String(x.machine)===String(m.id)&&!x.end);
   const active=(db.orders||[]).some(x=>String(x.machine)===String(m.id)&&x.status!=='Concluída'&&x.startedAt);
   const state=stopped?'stopped':active?'service':'running';
   return '<button type="button" class="rvtec-home-machine-card '+state+'" data-machine-id="'+escText(m.id)+'" aria-label="Abrir indicadores e histórico da máquina '+escText(m.name)+'">'+escText(m.name)+'</button>';
  }).join('')||'<div class="empty">Nenhuma máquina cadastrada.</div>';
 };
 document.addEventListener('click',function(e){const b=e.target.closest('.rvtec-home-machine-card');if(b)window.rvtecOpenMachineDetail(b.dataset.machineId);});
 document.addEventListener('keydown',function(e){if(e.key==='Escape')window.rvtecCloseMachineDetail();});
 const oldRender=window.render;
 if(typeof oldRender==='function')window.render=function(){oldRender.apply(this,arguments);window.rvtecRenderHomeMachineCards();};
 document.addEventListener('DOMContentLoaded',window.rvtecRenderHomeMachineCards);
 setTimeout(window.rvtecRenderHomeMachineCards,500);
})();
</script>
"""

# Aba Atendimento: painel de visualização das OS já iniciadas, sem duplicar apontamentos.
nav_anchor = '<button data-tab="apontamentos"'
if 'data-tab="atendimento"' not in s and nav_anchor in s:
    s=s.replace(nav_anchor, '<button data-tab="atendimento" data-label="Atendimento">🧰 Atendimento</button>'+nav_anchor, 1)
section_anchor = '<section id="apontamentos"'
attendance_section = """
<section id="atendimento" class="tab hidden">
 <h2>Atendimento</h2>
 <p class="muted">Visualização das OS em atendimento. O registro técnico e o encerramento continuam exclusivamente em Apontamentos.</p>
 <div id="rvtecActiveAttendanceList"></div>
</section>
"""
if 'id="atendimento"' not in s and section_anchor in s:
    s=s.replace(section_anchor, attendance_section+section_anchor, 1)
attendance_js = """
 window.rvtecGoToApontamento=function(id){tab('apontamentos');setTimeout(function(){document.getElementById('rvtec-ap-'+id)?.scrollIntoView({behavior:'smooth',block:'start'});},100);};
 window.rvtecRenderAttendanceView=function(){
  const el=document.getElementById('rvtecActiveAttendanceList');if(!el)return;
  const active=(db.orders||[]).filter(o=>o.status!=='Concluída'&&!!o.startedAt)
    .sort((a,b)=>new Date(a.startedAt)-new Date(b.startedAt));
  if(!active.length){el.innerHTML='<div class="panel empty">Nenhuma máquina em atendimento no momento.</div>';return;}
  el.innerHTML=active.map(o=>{
   const m=(db.machines||[]).find(x=>String(x.id)===String(o.machine));
   const tech=o.technician||o.assignee||'Técnico não informado';
   return '<article class="panel" style="border-left:6px solid #e2b83f;margin:10px 0">'+
    '<h3>'+escText(m?.name||('Máquina '+o.machine))+'</h3>'+
    '<div><b>Especialidade:</b> '+escText(o.specialty||'Não informada')+'</div>'+
    '<div><b>Técnico:</b> '+escText(tech)+'</div>'+
    '<div><b>Início:</b> '+(o.startedAt?new Date(o.startedAt).toLocaleString('pt-BR'):'—')+'</div>'+
    '<div><b>OS:</b> #'+escText(String(o.id).slice(-5))+' · '+escText(o.desc||'Sem descrição')+'</div>'+
    '<div class="actions"><button class="primary" type="button" onclick="tab(\'apontamentos\');setTimeout(()=>document.getElementById(\'rvtec-ap-'+ '+o.id+' +\')?.scrollIntoView({behavior:\'smooth\',block:\'start\'}),100)">Abrir OS</button></div>'+
   '</article>';
  }).join('');
 };
"""
js_anchor = " window.rvtecRenderHomeMachineCards=function(){"
if 'window.rvtecRenderAttendanceView=function' not in s and js_anchor in s:
    s=s.replace(js_anchor, attendance_js+js_anchor, 1)
s=s.replace("window.rvtecRenderHomeMachineCards();};", "window.rvtecRenderHomeMachineCards();window.rvtecRenderAttendanceView();};", 1)
s=s.replace("document.addEventListener('DOMContentLoaded',window.rvtecRenderHomeMachineCards);", "document.addEventListener('DOMContentLoaded',function(){window.rvtecRenderHomeMachineCards();window.rvtecRenderAttendanceView();});", 1)
s=s.replace("setTimeout(window.rvtecRenderHomeMachineCards,500);", "setTimeout(function(){window.rvtecRenderHomeMachineCards();window.rvtecRenderAttendanceView();},500);", 1)

pos=s.lower().rfind("</body>")
if pos<0: raise SystemExit("HTML sem fechamento BODY")
s=s[:pos]+style+modal+js+s[pos:]
p.write_text(s,encoding="utf-8")
print("Correção de cartões clicáveis e ficha de máquina adicionada.")

# Regra permanente: os avisos vermelhos permanecem estáticos, sem animação.
s=s.replace('</style>', '''
/* RVTEC: vermelho fixo, sem piscar */
nav button.rvtec-machine-stopped,
#rvtecStoppedMachinesCard.rvtec-order-alert,
#rvtecStoppedMachinesCard.rvtec-order-alert *,
.rvtec-home-machine-card.stopped {
 animation:none!important;
}
'''+ '</style>', 1)
p.write_text(s,encoding="utf-8")
