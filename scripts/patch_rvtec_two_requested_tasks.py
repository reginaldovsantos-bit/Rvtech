from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')

# Machine tiles: preserve exact ID and make taps work in Android WebView.
old='onclick="rvtecOpenMachineDetails(\${Number(m.id)})"'
new='onclick="rvtecOpenMachineDetails(\${JSON.stringify(String(m.id))})"'
if old not in s:
    raise SystemExit('Não encontrei o manipulador original dos cartões de máquina.')
s=s.replace(old,new,1)
marker='function rvtecOpenMachineDetails(id){'
if marker not in s: raise SystemExit('Função rvtecOpenMachineDetails não encontrada.')
delegation=r'''/* rvtec-machine-tap-fix */
(function(){
 const install=()=>{
  const grid=document.getElementById('rvtecMachineGrid');
  if(!grid||grid.dataset.rvtecTapFix==='1')return;
  grid.dataset.rvtecTapFix='1';
  grid.addEventListener('click',function(ev){
   const tile=ev.target.closest('.rvtec-machine-tile');
   if(!tile||!grid.contains(tile))return;
   const inline=tile.getAttribute('onclick')||'';
   const match=inline.match(/rvtecOpenMachineDetails\((['"])(.*?)\1\)/);
   if(match){ev.preventDefault();ev.stopPropagation();window.rvtecOpenMachineDetails(match[2]);}
  },true);
 };
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',install,{once:true});else install();
 const originalRender=window.render;
 if(typeof originalRender==='function'&&!window.rvtecMachineTapRenderWrapped){
  window.render=function(){const result=originalRender.apply(this,arguments);install();return result;};
  window.rvtecMachineTapRenderWrapped=true;
 }
})();
'''
if 'rvtec-machine-tap-fix' not in s: s=s.replace(marker,delegation+'\n'+marker,1)

# Safe OS IDs in the quick maintenance task/close controls.
s=s.replace("const tasks=o.apontamentos||[],id=escv(o.id);","const tasks=o.apontamentos||[],id=escv(o.id),callId=JSON.stringify(String(o.id));",1)
s=s.replace('onclick="rvtecHomeAddTask(\'+id+\')"','onclick="rvtecHomeAddTask(\'+callId+\')"',1)
s=s.replace('onclick="rvtecHomeCloseOrder(\'+id+\')"','onclick="rvtecHomeCloseOrder(\'+callId+\')"',1)

# One machine at a time per status card; red/yellow rotate independently.
oldblock="""  red.innerHTML=reds.length?reds.map(m=>{const st=(db.stops||[]).find(x=>String(x.machine)===String(m.id)&&!x.end),o=(db.orders||[]).find(x=>String(x.machine)===String(m.id)&&x.status!=='Concluída');return '<div>Máq. '+escv(num(m))+' • '+escv(spec(o,m,st))+'</div>';}).join(''):'Nenhuma máquina parada';
  yellow.innerHTML=yellows.length?yellows.map(m=>{const o=orderFor(m),st=(db.stops||[]).find(x=>String(x.machine)===String(m.id)&&!x.end);return '<div>'+escv(o?.technician||o?.assignee||st?.owner||'Técnico não informado')+' • Máq. '+escv(num(m))+' • '+escv(spec(o,m,st))+'</div>';}).join(''):'Nenhuma máquina em atendimento';"""
newblock="""  window.rvtecHomeRedItems=reds.map(m=>{const st=(db.stops||[]).find(x=>String(x.machine)===String(m.id)&&!x.end),o=(db.orders||[]).find(x=>String(x.machine)===String(m.id)&&x.status!=='Concluída');return 'Máq. '+escv(num(m))+' • '+escv(spec(o,m,st));});
  window.rvtecHomeYellowItems=yellows.map(m=>{const o=orderFor(m),st=(db.stops||[]).find(x=>String(x.machine)===String(m.id)&&!x.end);return escv(o?.technician||o?.assignee||st?.owner||'Técnico não informado')+' • Máq. '+escv(num(m))+' • '+escv(spec(o,m,st));});
  const cycle=(items,index)=>items.length?items[((index||0)%items.length)]:'Nenhuma máquina parada';
  red.textContent=cycle(window.rvtecHomeRedItems,window.rvtecHomeRedIndex||0);
  yellow.textContent=cycle(window.rvtecHomeYellowItems,window.rvtecHomeYellowIndex||0);"""
if oldblock not in s: raise SystemExit('Renderização dos cartões vermelho/amarelo não encontrada.')
s=s.replace(oldblock,newblock,1)

timer="""(function(){
 if(window.rvtecHomeMachineRotationTimer)return;
 window.rvtecHomeMachineRotationTimer=setInterval(function(){
  const r=window.rvtecHomeRedItems||[],y=window.rvtecHomeYellowItems||[];
  if(r.length>1)window.rvtecHomeRedIndex=((window.rvtecHomeRedIndex||0)+1)%r.length;
  if(y.length>1)window.rvtecHomeYellowIndex=((window.rvtecHomeYellowIndex||0)+1)%y.length;
  const red=document.getElementById('rvtecStoppedMachineName'),yellow=document.getElementById('rvtecAttendanceMachineNames');
  if(red&&r.length)red.textContent=r[window.rvtecHomeRedIndex||0];
  if(yellow&&y.length)yellow.textContent=y[window.rvtecHomeYellowIndex||0];
 },10000);
})();
"""
if 'rvtecHomeMachineRotationTimer' not in s:
 pos=s.rfind('</body>')
 if pos<0: raise SystemExit('Fechamento body não encontrado.')
 s=s[:pos]+timer+'\n'+s[pos:]

if '#rvtecMachineGrid .rvtec-machine-tile{pointer-events:none' in s:
 raise SystemExit('Regra bloqueando clique individual encontrada.')
p.write_text(s,encoding='utf-8')
print('OK: clique das máquinas, IDs seguros e alternância independente de 10 segundos.')
