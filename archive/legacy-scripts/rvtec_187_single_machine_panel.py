from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Remove the obsolete standalone Atendimento navigation/section. The existing
# Apontamentos and Ordens workflows remain untouched.
s = re.sub(r'<button[^>]*data-tab=["\']atendimento["\'][^>]*>.*?</button>', '', s, count=1, flags=re.S)
s = re.sub(r'<section id=["\']atendimento["\'][^>]*>.*?</section>', '', s, count=1, flags=re.S)

# Add exactly one panel navigation entry.
if 'data-tab="painelMaquinas"' not in s:
    anchor = '<button data-tab="maquinas"'
    if anchor not in s:
        raise SystemExit("Navegação da aba Máquinas não encontrada")
    s = s.replace(anchor, '<button data-tab="painelMaquinas" data-label="Painel de Máquinas">▦ Painel de Máquinas</button>' + anchor, 1)

# Add the single state panel without duplicating any existing module.
if 'id="rvtecUnifiedMachineStates"' not in s:
    anchor = '<section id="maquinas"'
    if anchor not in s:
        raise SystemExit("Seção Máquinas não encontrada")
    section = '''<section id="painelMaquinas" class="tab hidden">
<h2>Painel de Máquinas</h2>
<p class="muted">Estado atual das máquinas conforme as Ordens de Serviço.</p>
<div id="rvtecUnifiedMachineStates" class="rvtec-unified-state-grid" aria-live="polite"></div>
</section>
'''
    s = s.replace(anchor, section + anchor, 1)

# Use active OS records only; accepted OS takes precedence over unopened OS.
if 'function rvtecRenderUnifiedMachineStates()' not in s:
    anchor = 'function rvtecRenderMachineOverview(){'
    if anchor not in s:
        raise SystemExit("Ponto de inserção do render do painel não encontrado")
    js = r'''
function rvtecRenderUnifiedMachineStates(){
 const host=document.getElementById('rvtecUnifiedMachineStates');
 if(!host||typeof db==='undefined')return;
 const unique=new Map();
 (Array.isArray(db.machines)?db.machines:[]).forEach(m=>{
  if(m&&m.id!==undefined&&m.id!==null&&!unique.has(String(m.id)))unique.set(String(m.id),m);
 });
 const groups={red:[],yellow:[],green:[]};
 unique.forEach(m=>{const st=rvtecMachineState(m.id);(groups[st.key]||groups.green).push(m);});
 const defs=[['red','OS abertas — aguardando atendimento'],['yellow','Em atendimento'],['green','Máquinas liberadas']];
 host.innerHTML=defs.map(([key,label])=>{
  const list=groups[key];
  const rows=list.length?list.map(m=>{
   const number=typeof rvtecMachineNumber==='function'?rvtecMachineNumber(m):String(m.code||m.name||m.id);
   return '<li><button type="button" data-rvtec-panel-machine="'+String(m.id).replace(/&/g,'&amp;').replace(/"/g,'&quot;')+'">'+esc(String(number))+' — '+esc(String(m.name||'Máquina'))+'</button></li>';
  }).join(''):'<li class="muted">Nenhuma máquina</li>';
  return '<article class="rvtec-unified-state-card '+key+'"><h3>'+label+'</h3><div class="rvtec-state-count">'+list.length+'</div><ul>'+rows+'</ul></article>';
 }).join('');
}
document.addEventListener('click',function(e){
 const b=e.target.closest('[data-rvtec-panel-machine]');
 if(!b)return;
 const id=b.getAttribute('data-rvtec-panel-machine');
 tab('maquinas');
 setTimeout(()=>rvtecOpenMachineDetails(id),100);
});
'''
    s = s.replace(anchor, js + '\n' + anchor, 1)

# Refresh panel from the existing main render cycle.
render_start = s.find('function render(){')
if render_start < 0:
    raise SystemExit("Função render() não encontrada")
render_end = s.find('\nfunction ', render_start + 15)
if render_end < 0:
    render_end = len(s)
render_block = s[render_start:render_end]
if 'rvtecRenderUnifiedMachineStates();' not in render_block:
    call = 'rvtecRenderMachineOverview();'
    pos = render_block.find(call)
    if pos < 0:
        raise SystemExit("Chamada rvtecRenderMachineOverview() não encontrada dentro de render()")
    pos += len(call)
    render_block = render_block[:pos] + '\nrvtecRenderUnifiedMachineStates();' + render_block[pos:]
    s = s[:render_start] + render_block + s[render_end:]

# The home dashboard remains neutral; colors exist only in the new panel.
css = r'''
<style id="rvtec-187-single-panel-final">
.rvtec-unified-state-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.rvtec-unified-state-card{border:2px solid #d6dee8;border-radius:14px;padding:14px;background:#fff;color:#263445;min-width:0}
.rvtec-unified-state-card h3{margin:0 0 8px;font-size:16px}
.rvtec-unified-state-card .rvtec-state-count{font-size:30px;font-weight:900;margin-bottom:10px}
.rvtec-unified-state-card ul{list-style:none;padding:0;margin:0;display:grid;gap:7px}
.rvtec-unified-state-card li{border-top:1px solid rgba(0,0,0,.12);padding-top:7px;overflow-wrap:anywhere}
.rvtec-unified-state-card button{border:0;background:transparent;color:inherit;font:inherit;font-weight:800;text-align:left;padding:0;cursor:pointer}
.rvtec-unified-state-card.red{background:#c62828;border-color:#8f1515;color:#fff}
.rvtec-unified-state-card.yellow{background:#f2c230;border-color:#bd8b00;color:#302400}
.rvtec-unified-state-card.green{background:#16834b;border-color:#0d6337;color:#fff}
#inicio #rvtecStoppedMachinesCard,#inicio #rvtecAttendanceMachinesCard,#inicio #rvtecMachinesOperatingCard,
#inicio #rvtecStoppedMachinesCard *,#inicio #rvtecAttendanceMachinesCard *,#inicio #rvtecMachinesOperatingCard *{
 background:var(--card,#fff)!important;color:var(--text,#17324d)!important;border-color:var(--line,#d5e0ea)!important;
 animation:none!important;animation-name:none!important;transition:none!important;filter:none!important;box-shadow:none!important
}
#inicio .stat{animation:none!important;transition:none!important;filter:none!important}
#inicio .rvtec-stopped-machine-name{color:var(--text,#17324d)!important}
.rvtec-machine-tile,.rvtec-stop-card{animation:none!important;transition:none!important;filter:none!important}
</style>
'''
if 'id="rvtec-187-single-panel-final"' not in s:
    pos = s.lower().rfind('</body>')
    if pos < 0:
        raise SystemExit("Fechamento BODY não encontrado")
    s = s[:pos] + css + '\n' + s[pos:]

# Guardrails: no separate Atendimento tab; exactly one panel section; no blinking in home.
if 'data-tab="atendimento"' in s or 'id="atendimento"' in s:
    raise SystemExit("Aba Atendimento separada ainda existe")
if s.count('id="painelMaquinas"') != 1 or s.count('id="rvtecUnifiedMachineStates"') != 1:
    raise SystemExit("Painel duplicado ou ausente")
if 'rvtecRenderUnifiedMachineStates();' not in s:
    raise SystemExit("Render do painel não conectado ao ciclo principal")
p.write_text(s, encoding="utf-8")
print("OK: painel único, Início neutro, estados sem piscar, sem aba Atendimento duplicada.")
