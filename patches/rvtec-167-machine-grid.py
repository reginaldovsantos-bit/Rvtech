from pathlib import Path

p = Path("RVTEC_Android/app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

style = r"""
<style id="rvtec-machine-grid-168">
#maquinas{background:#eaf3fb}
#maquinas>h2{color:#17365d;font-weight:900}
#maquinas .rvtec-machine-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;margin:10px 0}
#maquinas .rvtec-machine-tile{min-width:0;min-height:64px;padding:8px 3px;border:1px solid #c8d9e9;border-radius:10px;background:#f8fbff;color:#17365d;display:flex;align-items:center;justify-content:center;text-align:center;font-size:clamp(12px,3.3vw,17px);font-weight:950;line-height:1.12;overflow-wrap:anywhere;box-shadow:0 1px 3px #17365d18}
#maquinas .rvtec-machine-tile:focus{outline:2px solid #17365d;outline-offset:2px}
#maquinas .rvtec-machine-tile.rvtec-machine-green{background:#d9f2df;border-color:#78bd8a;color:#14532d}
#maquinas .rvtec-machine-tile.rvtec-machine-yellow{background:#ffedb5;border-color:#d6ad38;color:#624700}
#maquinas .rvtec-machine-tile.rvtec-machine-red{background:#b91c1c;border:2px solid #8f1111;color:#fff;animation:rvtecMachineTileBlink 10s infinite}
@keyframes rvtecMachineTileBlink{0%,49%{background:#b91c1c;color:#fff}50%,100%{background:#fff1f2;color:#991b1b}}
#maquinas .rvtec-machine-detail{position:relative;margin:10px 0 14px;padding:14px 42px 14px 14px;border:1px solid #b9cde0;border-radius:12px;background:#fff;color:#172b45;box-shadow:0 2px 7px #17365d16}
#maquinas .rvtec-machine-detail h3{margin:0 0 8px;color:#17365d;font-weight:900}
#maquinas .rvtec-machine-collapse{position:absolute;right:8px;top:8px;width:24px;height:24px;min-width:24px;min-height:24px;padding:0;border:0;border-radius:7px;background:#e6eef7;color:#17365d;font-size:15px;font-weight:900;line-height:24px}
#maquinas .rvtec-machine-detail-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}
#maquinas .rvtec-machine-detail-cell{padding:7px;border-radius:8px;background:#eef5fb;min-width:0;overflow-wrap:anywhere}
#maquinas .rvtec-machine-detail-cell small{display:block;color:#52677e;font-size:11px;font-weight:700}
#maquinas .rvtec-machine-detail-cell strong{font-size:13px;color:#17365d}
#maquinas .rvtec-machine-history{margin-top:10px;font-size:12px;line-height:1.4}
#maquinas .rvtec-machine-history-item{padding:7px 0;border-top:1px solid #e2eaf2}
@media(max-width:360px){#maquinas .rvtec-machine-grid{gap:5px}#maquinas .rvtec-machine-tile{min-height:56px;padding:6px 2px}}
</style>
"""
if 'id="rvtec-machine-grid-168"' not in s:
    if "</head>" not in s: raise SystemExit("Não foi encontrado </head>.")
    s = s.replace("</head>", style + "\n</head>", 1)

if "rvtecSelectedMachineId" not in s:
    anchor = "let editingMachineId=null;"
    if anchor not in s: raise SystemExit("Não foi encontrada editingMachineId.")
    s = s.replace(anchor, anchor + "\nlet rvtecSelectedMachineId=null;", 1)

if "function rvtecRenderMachineList()" not in s:
    anchor = "function render(){"
    if anchor not in s: raise SystemExit("Não foi encontrada render().")
    helpers = r'''
function rvtecToggleMachineDetails(id){rvtecSelectedMachineId=String(rvtecSelectedMachineId)===String(id)?null:id;render()}
function rvtecCloseMachineDetails(){rvtecSelectedMachineId=null;render()}
function rvtecRenderMachineList(){
 const machines=Array.isArray(db.machines)?db.machines:[];
 if(!machines.length)return '<div class="empty">Nenhuma máquina cadastrada.</div>';
 const selected=machines.find(m=>String(m.id)===String(rvtecSelectedMachineId));
 const tiles=machines.map(m=>{
  const stopped=(db.stops||[]).some(st=>String(st.machine)===String(m.id)&&!st.end);
  const servicing=!stopped&&(db.orders||[]).some(o=>String(o.machine)===String(m.id)&&o.status!=='Concluída');
  const cls=stopped?'rvtec-machine-red':servicing?'rvtec-machine-yellow':'rvtec-machine-green';
  const label=esc(m.name||m.code||'Máquina');
  return '<button type="button" class="rvtec-machine-tile '+cls+'" onclick="rvtecToggleMachineDetails('+JSON.stringify(m.id)+')" aria-label="Detalhes '+label+'">'+label+'</button>';
 }).join('');
 if(!selected)return '<div class="rvtec-machine-grid">'+tiles+'</div>';
 const history=(db.stops||[]).filter(st=>String(st.machine)===String(selected.id)).sort((a,b)=>String(b.start||'').localeCompare(String(a.start||'')));
 const stopped=history.some(st=>!st.end);
 const servicing=!stopped&&(db.orders||[]).some(o=>String(o.machine)===String(selected.id)&&o.status!=='Concluída');
 const status=stopped?'PARADA':servicing?'EM ATENDIMENTO':'EM OPERAÇÃO';
 const statusLabel=stopped?'Aberta':servicing?'Ordem em andamento':'Disponível';
 const last=history.slice(0,3).map(st=>'<div class="rvtec-machine-history-item"><strong>'+esc(st.cause||'Causa não informada')+'</strong><br><span>'+esc(st.start||'Data não informada')+' • '+(st.end?'Encerrada':'Em aberto')+(st.owner?' • '+esc(st.owner):'')+'</span></div>').join('');
 const detail='<section class="rvtec-machine-detail" aria-label="Detalhes da máquina"><button type="button" class="rvtec-machine-collapse" onclick="rvtecCloseMachineDetails()" aria-label="Recolher detalhes">⌃</button><h3>'+esc(selected.name||'Máquina')+'</h3><div class="rvtec-machine-detail-grid"><div class="rvtec-machine-detail-cell"><small>Status</small><strong>'+status+'</strong></div><div class="rvtec-machine-detail-cell"><small>Identificação / código</small><strong>'+esc(selected.code||'Não informado')+'</strong></div><div class="rvtec-machine-detail-cell"><small>Setor / especialidade</small><strong>'+esc(selected.sector||'Não informada')+'</strong></div><div class="rvtec-machine-detail-cell"><small>Técnico responsável</small><strong>'+esc(selected.owner||'Não informado')+'</strong></div><div class="rvtec-machine-detail-cell"><small>Produção</small><strong>'+(Number(selected.kgH||0)>0?Number(selected.kgH).toLocaleString('pt-BR')+' kg/h':'Não informada')+'</strong></div><div class="rvtec-machine-detail-cell"><small>Horas programadas</small><strong>'+Number(selected.hoursDay||24)+' h/dia</strong></div><div class="rvtec-machine-detail-cell"><small>Histórico de paradas</small><strong>'+history.length+'</strong></div><div class="rvtec-machine-detail-cell"><small>Situação</small><strong>'+statusLabel+'</strong></div></div><div class="rvtec-machine-history"><strong>Últimas paradas</strong>'+(last||'<div class="rvtec-machine-history-item">Sem histórico de paradas registrado.</div>')+'</div><div class="actions"><button class="secondary" onclick="editMachine('+JSON.stringify(selected.id)+')">Editar máquina</button><button class="primary" onclick="tab(\'apontamento\')">Abrir Apontamento</button></div></section>';
 return '<div class="rvtec-machine-grid">'+tiles+'</div>'+detail;
}
'''
    s = s.replace(anchor, helpers + "\n" + anchor, 1)

lines=s.splitlines()
matches=[i for i,line in enumerate(lines) if "$('machineList').innerHTML=" in line]
if len(matches)!=1: raise SystemExit("Esperava uma única linha de renderização de machineList; encontrei "+str(len(matches)))
i=matches[0]
if "editingMachineId===m.id" not in lines[i] or "deleteMachine(id)" not in lines[i]:
    raise SystemExit("Linha original de máquinas não corresponde ao código esperado; patch cancelado.")
lines[i] = """$('machineList').innerHTML=editingMachineId!==null?(()=>{const m=db.machines.find(x=>x.id===editingMachineId);if(!m)return rvtecRenderMachineList();return '<div class="item"><div style="flex:1"><h3>Editar máquina</h3><label>Nome / identificação *</label><input id="editMName" value="'+esc(m.name)+'"><label>Setor</label><input id="editMSector" value="'+esc(m.sector||'')+'"><label>Patrimônio / código</label><input id="editMCode" value="'+esc(m.code||'')+'"><label>Responsável</label><input id="editMOwner" value="'+esc(m.owner||'')+'"><label>Produção / peso (kg/h)</label><input id="editMKgH" type="number" min="0" step="0.1" value="'+(Number(m.kgH||0)||'')+'"><label>Horas programadas por dia *</label><input id="editMHours" type="number" min="1" max="24" step="0.5" value="'+Number(m.hoursDay||24)+'"><div class="actions"><button class="primary" onclick="saveMachineEdit('+m.id+')">Salvar alterações</button><button class="secondary" onclick="cancelMachineEdit()">Cancelar</button></div></div></div>'})():rvtecRenderMachineList();"""
s="\n".join(lines)+"\n"
for marker in ['rvtec-machine-grid-168','rvtecSelectedMachineId','rvtecRenderMachineList','rvtec-machine-detail','rvtec-machine-collapse']:
    if marker not in s: raise SystemExit("Validação falhou: "+marker)
p.write_text(s,encoding="utf-8")
print("MACHINE_GRID_PATCH_OK")
