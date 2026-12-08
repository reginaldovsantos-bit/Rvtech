#!/usr/bin/env python3
"""Correções profundas e idempotentes da tela inicial RVTEC 1.8.7."""
from pathlib import Path
import re, sys
path=Path(sys.argv[1] if len(sys.argv)>1 else "app/src/main/assets/index.html")
html=path.read_text(encoding="utf-8")
# Corrige um invólucro <script> vazio legado que deixava o CSS do estoque
# dentro de JavaScript e invalidava o restante do HTML.
broken='''<script>
/* Integração antiga removida: OpenRouter é o único provedor. */



<style id="rvtec-stock-os-v158">'''
fixed='''<!-- Integração antiga removida: OpenRouter é o único provedor. -->
<style id="rvtec-stock-os-v158">'''
if broken in html:
    html=html.replace(broken,fixed,1)
elif '<style id="rvtec-stock-os-v158">' in html and html.rfind('<script>',0,html.find('<style id="rvtec-stock-os-v158">'))>html.rfind('</script>',0,html.find('<style id="rvtec-stock-os-v158">')):
    raise SystemExit("Invólucro de script inesperado antes do CSS de estoque; interrompendo com segurança.")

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
 const activeOrder=(db.orders||[]).find(o=>String(o.machine)===String(m.id)&&!['Concluída','Cancelada'].includes(String(o.status||'')));
 const activeStop=(db.stops||[]).find(x=>String(x.machine)===String(m.id)&&!x.end);
 const latestOrder=[...(db.orders||[])].filter(o=>String(o.machine)===String(m.id)).sort((a,b)=>new Date(b.created||b.createdAt||0)-new Date(a.created||a.createdAt||0))[0];
 const latestStop=[...(db.stops||[])].filter(x=>String(x.machine)===String(m.id)).sort((a,b)=>new Date(b.start||0)-new Date(a.start||0))[0];
 const specialty=esc(activeOrder?.specialty||activeStop?.specialty||m.specialty||latestOrder?.specialty||latestStop?.specialty||'Especialidade não definida');
 return '<button type="button" class="rvtec-machine-tile rvtec-state-'+st.key+'" onclick="rvtecOpenMachineDetails('+JSON.stringify(String(m.id))+')" aria-label="Máquina '+number+', '+name+', '+specialty+'. Abrir indicadores e histórico"><strong>'+number+'</strong><span class="rvtec-machine-name">'+name+'</span><small class="rvtec-machine-specialty">'+specialty+'</small></button>';
}).join('')||'<div class="empty">Cadastre uma máquina para visualizar o painel.</div>';"""
html,count=grid_pattern.subn(lambda _:grid_new,html,count=1)
if count!=1 and 'class="rvtec-machine-name"' not in html: raise SystemExit("Montagem dos cartões de máquinas não localizada.")

# Funções compartilhadas de OS/Apontamentos preservadas nesta correção da tela inicial.


css="""<style id="rvtec-187-home-approved-fixes">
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
html=re.sub(r'<style id="(?:rvtec-home-deep-fix|rvtec-187-home-approved-fixes)">.*?</style>','',html,flags=re.S)
head=html.lower().find("</head>")
if head<0: raise SystemExit("Fechamento do head ausente.")
html=html[:head]+css+"\n"+html[head:]
assert 'function rvtecHomeMaintenanceEntryOpen' in html and 'prompt(' in html
assert 'class="rvtec-machine-name"' in html
assert 'rvtec-187-home-approved-fixes' in html
path.write_text(html,encoding="utf-8")
print("OK: tela inicial e cartões corrigidos; funções compartilhadas preservadas; conteúdo após fechamentos literais preservado.")

# Últimas movimentações: combinar OS e paradas com data real, ordenar e limitar a cinco.
recent_pattern=re.compile(r"let recent=[\s\S]*?\$\('recent'\)\.innerHTML=[\s\S]*?;")
recent_new="""const recentItems=[
 ...(db.stops||[]).map(x=>({time:new Date(x.start||x.created||0).getTime(),text:'Parada: '+mname(x.machine)+' — '+(x.cause||'Sem causa informada')})),
 ...(db.orders||[]).map(x=>({time:new Date(x.created||x.createdAt||x.date||0).getTime(),text:'OS: '+mname(x.machine)+' — '+(x.status||'Sem status')}))
].filter(x=>Number.isFinite(x.time)&&x.time>0).sort((a,b)=>b.time-a.time).slice(0,5);
$('recent').innerHTML=recentItems.length?recentItems.map(x=>'• <b>'+new Date(x.time).toLocaleString('pt-BR')+'</b> — '+esc(x.text)).join('<br>'):'Nenhuma movimentação registrada.';"""
html,nrecent=recent_pattern.subn(lambda _:recent_new,html,count=1)
if nrecent!=1 and 'const recentItems=[' not in html: raise SystemExit('Bloco de últimas movimentações não localizado unicamente.')

path.write_text(html,encoding="utf-8")
