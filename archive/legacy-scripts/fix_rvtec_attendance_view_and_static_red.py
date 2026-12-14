from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")

# Add Atendimento to the existing navigation, without replacing any module.
nav='<button data-tab="apontamentos"'
if 'data-tab="atendimento"' not in s:
    if nav not in s: raise SystemExit("Botão da aba Apontamentos não encontrado")
    s=s.replace(nav, '<button data-tab="atendimento" data-label="Atendimento">🧰 Atendimento</button>'+nav, 1)

# Add a read-only view. OS creation/closure remain in their existing modules.
anchor='<section id="apontamentos"'
if 'id="atendimento"' not in s:
    section='''<section id="atendimento" class="tab hidden">
<h2>Atendimento</h2>
<p class="muted">Máquinas com OS em atendimento. O registro técnico e o encerramento continuam em Apontamentos.</p>
<div id="rvtecActiveAttendanceList"></div>
</section>
'''
    if anchor not in s: raise SystemExit("Seção Apontamentos não encontrada")
    s=s.replace(anchor, section+anchor, 1)

js='''<script id="rvtec-attendance-view-fix">
(function(){
 function renderAttendance(){
  const el=document.getElementById("rvtecActiveAttendanceList");
  if(!el || typeof db==="undefined") return;
  const orders=(db.orders||[]).filter(o=>o.status!=="Concluída" && !!o.startedAt)
    .sort((a,b)=>new Date(a.startedAt)-new Date(b.startedAt));
  if(!orders.length){el.innerHTML='<div class="panel empty">Nenhuma máquina em atendimento no momento.</div>';return;}
  el.innerHTML=orders.map(o=>{
   const m=(db.machines||[]).find(x=>String(x.id)===String(o.machine));
   const machine=m?m.name:("Máquina "+o.machine);
   const tech=o.technician||o.assignee||"Não informado";
   const safe=v=>typeof esc==="function"?esc(String(v??"")):String(v??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
   return '<article class="panel" style="border-left:6px solid #d6a51d;margin:10px 0">'+
    '<h3>'+safe(machine)+'</h3>'+
    '<p><b>Especialidade:</b> '+safe(o.specialty||"Não informada")+'</p>'+
    '<p><b>Técnico:</b> '+safe(tech)+'</p>'+
    '<p><b>Início:</b> '+(o.startedAt?new Date(o.startedAt).toLocaleString("pt-BR"):"—")+'</p>'+
    '<p><b>OS:</b> #'+safe(String(o.id).slice(-5))+' · '+safe(o.desc||"Sem descrição")+'</p>'+
    '<div class="actions"><button type="button" class="primary" data-open-ap="'+safe(o.id)+'">Ver OS em Apontamentos</button></div>'+
   '</article>';
  }).join("");
 }
 document.addEventListener("click",function(e){
  const b=e.target.closest("[data-open-ap]");
  if(!b)return;
  const id=b.getAttribute("data-open-ap");
  if(typeof tab==="function")tab("apontamentos");
  setTimeout(()=>document.getElementById("rvtec-ap-"+id)?.scrollIntoView({behavior:"smooth",block:"start"}),120);
 });
 const oldRender=window.render;
 if(typeof oldRender==="function")window.render=function(){oldRender.apply(this,arguments);renderAttendance();};
 document.addEventListener("DOMContentLoaded",renderAttendance);
 setTimeout(renderAttendance,700);
 window.rvtecRenderAttendanceView=renderAttendance;
})();
</script>
'''
if 'id="rvtec-attendance-view-fix"' not in s:
    pos=s.lower().rfind("</body>")
    if pos<0: raise SystemExit("Fechamento BODY não encontrado")
    s=s[:pos]+js+s[pos:]

# Permanently disable blinking on red machine alerts, including legacy navigation animation.
static_css='''<style id="rvtec-static-red-status">
nav button.rvtec-machine-stopped,
#rvtecStoppedMachinesCard,
#rvtecStoppedMachinesCard *,
.rvtec-machine-tile.rvtec-state-red,
.rvtec-stop-card.rvtec-stop-red,
.rvtec-home-machine-card.stopped {
 animation:none!important;
 animation-name:none!important;
 transition:none!important;
 filter:none!important;
}
</style>
'''
if 'id="rvtec-static-red-status"' not in s:
    pos=s.lower().rfind("</body>")
    s=s[:pos]+static_css+s[pos:]

p.write_text(s,encoding="utf-8")
print("Atendimento visual e vermelho estático aplicados.")
