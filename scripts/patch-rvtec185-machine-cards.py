from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
old="""return '<article class="home-machine-status '+(state==='stop'?'is-stopped':state==='service'?'is-service':'is-production')+'"><div class="home-machine-status-main"><strong>MÁQUINA '+esc(mname(m.id))+'</strong><span>'+esc(specialty)+'</span></div><div class="home-machine-status-info"><b>'+label+'</b>'+(state==='service'?'<span>TÉCNICO: '+esc(tech||'Não identificado')+'</span>':state==='stop'?'<span>Aguardando início do atendimento</span>':'<span>Em produção</span>')+'</div></article>';"""
neu="""return '<article class="home-machine-status '+(state==='stop'?'is-stopped':state==='service'?'is-service':'is-production')+'" role="button" tabindex="0" aria-label="Abrir indicadores e histórico da máquina '+esc(mname(m.id))+'" onclick="rvtecOpenMachineCard('+Number(m.id)+')" onkeydown="if(event.key===\\'Enter\\'||event.key===\\' \\'){event.preventDefault();rvtecOpenMachineCard('+Number(m.id)+')}"><div class="home-machine-status-main"><strong>MÁQUINA '+esc(mname(m.id))+'</strong><span>'+esc(specialty)+'</span></div><div class="home-machine-status-info"><b>'+label+'</b>'+(state==='service'?'<span>TÉCNICO: '+esc(tech||'Não identificado')+'</span>':state==='stop'?'<span>Aguardando início do atendimento</span>':'<span>Em produção</span>')+'<span style="display:block;margin-top:7px;font-size:11px;font-weight:800">TOQUE PARA VER INDICADORES E HISTÓRICO ›</span></div></article>';"""
if old not in s:\n hits=[i for i,line in enumerate(s.splitlines(),1) if "home-machine-status" in line or "Situação das máquinas" in line]\n print("DEBUG linhas candidatas:",hits)\n lines=s.splitlines()\n for i in hits:\n  print("\\n".join(f"{n}: {lines[n-1]}" for n in range(max(1,i-2),min(len(lines),i+4)+1)))\n raise SystemExit("Cartões esperados não encontrados; veja DEBUG.")
s=s.replace(old,neu,1)
modal=r'''
<style id="rvtec-machine-card-modal-style">
.home-machine-status[role="button"]{cursor:pointer;touch-action:manipulation}
#rvtecMachineCardModal{position:fixed;inset:0;z-index:1001;background:#071827b8;display:none;align-items:center;justify-content:center;padding:14px}
#rvtecMachineCardModal.show{display:flex}
#rvtecMachineCardModal .rvtec-machine-modal{background:var(--card);color:var(--text);width:min(100%,620px);max-height:88vh;overflow:auto;border-radius:16px;padding:18px;box-shadow:0 18px 55px #0005}
#rvtecMachineCardModal .rvtec-kpi-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
#rvtecMachineCardModal .rvtec-kpi{background:var(--blue2);border-radius:10px;padding:10px}
#rvtecMachineCardModal .rvtec-kpi b{display:block;font-size:19px}
#rvtecMachineCardModal .rvtec-machine-entry{padding:9px 0;border-bottom:1px solid var(--line);font-size:13px}
</style>
<div id="rvtecMachineCardModal" onclick="if(event.target===this)rvtecCloseMachineCard()" role="dialog" aria-modal="true" aria-labelledby="rvtecMachineModalTitle"><div class="rvtec-machine-modal"><div style="display:flex;justify-content:space-between;gap:10px;align-items:center"><h2 id="rvtecMachineModalTitle">Máquina</h2><button class="secondary" type="button" onclick="rvtecCloseMachineCard()">Fechar ✕</button></div><div id="rvtecMachineModalContent"></div></div></div>
<script id="rvtec-machine-card-modal-logic">
function rvtecCloseMachineCard(){const m=document.getElementById('rvtecMachineCardModal');if(m)m.classList.remove('show')}
function rvtecOpenMachineCard(id){
 const m=(db.machines||[]).find(x=>String(x.id)===String(id));if(!m)return;
 const now=Date.now(),start=now-30*86400000,scheduled=Number(m.hoursDay||24)*30;
 const stops=(db.stops||[]).filter(x=>String(x.machine)===String(id)&&new Date(x.start).getTime()<now&&(!x.end||new Date(x.end).getTime()>start));
 let downtime=0;stops.forEach(x=>{const a=Math.max(start,new Date(x.start).getTime()),b=Math.min(now,x.end?new Date(x.end).getTime():now);downtime+=Math.max(0,b-a)/3600000});
 const failures=stops.length,uptime=Math.max(0,scheduled-downtime),mtbf=failures?uptime/failures:null,mttr=failures?downtime/failures:null,availability=scheduled?uptime/scheduled*100:0,fmt=v=>v===null?'—':v.toFixed(1)+' h';
 const orders=(db.orders||[]).filter(x=>String(x.machine)===String(id)).slice(-8).reverse(),diagnostics=(db.diagnostics||[]).filter(x=>String(x.machine)===String(id)).slice(-8).reverse(),history=stops.slice().sort((a,b)=>new Date(b.start)-new Date(a.start)).slice(0,10);
 const entries=(arr,fn,empty)=>arr.length?arr.map(x=>'<div class="rvtec-machine-entry">'+fn(x)+'</div>').join(''):'<div class="muted">'+empty+'</div>';
 document.getElementById('rvtecMachineModalContent').innerHTML='<div class="muted">'+esc(m.sector||'Setor não informado')+' • '+esc(m.code||'Sem patrimônio')+' • '+Number(m.kgH||0)+' kg/h</div><h3>Indicadores — últimos 30 dias</h3><div class="rvtec-kpi-grid"><div class="rvtec-kpi">Disponibilidade<b>'+availability.toFixed(1)+'%</b></div><div class="rvtec-kpi">MTBF<b>'+fmt(mtbf)+'</b></div><div class="rvtec-kpi">MTTR<b>'+fmt(mttr)+'</b></div><div class="rvtec-kpi">Horas paradas<b>'+fmt(downtime)+'</b></div><div class="rvtec-kpi">Quantidade de paradas<b>'+failures+'</b></div><div class="rvtec-kpi">Horas programadas<b>'+fmt(scheduled)+'</b></div></div><h3>Histórico de paradas</h3>'+entries(history,x=>'<b>'+new Date(x.start).toLocaleString("pt-BR")+'</b><br>'+esc(x.cause||'Causa não informada')+' • '+(x.end?'Finalizada':'Em aberto')+' • '+esc(duration(x)),'Nenhuma parada registrada.')+'<h3>Ordens de serviço</h3>'+entries(orders,x=>'<b>OS #'+String(x.id).slice(-5)+'</b> • '+esc(x.status||'')+'<br>'+esc(x.desc||''),'Nenhuma OS registrada.')+'<h3>Diagnósticos técnicos</h3>'+entries(diagnostics,x=>'<b>'+esc(x.part||'Componente não informado')+'</b> • '+esc(x.code||'')+'<br>'+esc(x.symptom||''),'Nenhum diagnóstico registrado.');
 document.getElementById('rvtecMachineCardModal').classList.add('show');
}
document.addEventListener('keydown',e=>{if(e.key==='Escape')rvtecCloseMachineCard()});
</script>
'''
if '</body>' not in s: raise SystemExit("Fechamento body não encontrado.")
s=s.replace('</body>',modal+'\\n</body>',1)
p.write_text(s,encoding="utf-8")
print("Cartões clicáveis adicionados ao asset Android.")

print('RVTEC 1.8.5 card patch ready for Android build.')
