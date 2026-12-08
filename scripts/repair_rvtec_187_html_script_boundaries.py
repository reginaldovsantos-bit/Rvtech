from pathlib import Path
import re

html = Path("app/src/main/assets/index.html")
s = html.read_text(encoding="utf-8")

# Remove the accidental outer script wrapper. It was swallowing the stock CSS
# and the v1.5.8 stock/OS JavaScript block.
s, wrapper_count = re.subn(
    r'<script>\s*/\* Integração antiga removida: OpenRouter é o único provedor\. \*/\s*',
    '',
    s,
    count=1,
    flags=re.I
)
if wrapper_count == 0 and 'Integração antiga removida: OpenRouter é o único provedor.' in s:
    if re.search(r'<script>\s*/\* Integração antiga removida:', s, re.I):
        raise SystemExit("Não foi possível reparar com segurança o wrapper de script.")

def replace_function(source, name, replacement):
    if name in ("finishStop", "saveStopEdit"):
        pattern = re.compile(rf'^function\s+{re.escape(name)}\s*\([^)]*\)\s*\{{[^\n]*\}}', re.M)
    else:
        pattern = re.compile(
            rf'^function\s+{re.escape(name)}\s*\([^\n]*\)\s*\{{.*?^\}}',
            re.M | re.S
        )
    result, count = pattern.subn(replacement.rstrip(), source, count=1)
    if count != 1:
        raise SystemExit(f"Função {name} não localizada ou ambígua: {count}")
    return result

# Closing an OS from the simplified Apontamento must also close its linked stop.
old = "if(stop){stop.orderId=o.id;o.stopId=stop.id;o.downtimeEndAt=null;o.downtimeMinutes=null;}"
new = """if(stop){
   const stopStart=stop.start||o.downtimeStartAt||start;
   stop.orderId=o.id;stop.stopId=stop.id;stop.end=stop.end||now;stop.status='Finalizada';
   stop.solution=solution;stop.machineReleased=true;stop.releasedAt=stop.end;stop.releasedBy=technician;
   o.stopId=stop.id;o.machineStopped=true;o.downtimeStartAt=o.downtimeStartAt||stopStart;
   o.downtimeEndAt=stop.end;o.downtimeMinutes=Math.max(0,Math.round((new Date(stop.end)-new Date(stopStart))/60000));
  }"""
if old in s:
    s = s.replace(old, new, 1)
elif "stop.end=stop.end||now;stop.status='Finalizada'" not in s:
    raise SystemExit("Trecho de fechamento da parada em rvtecCloseSimpleOrder não localizado.")

# Manual release cannot bypass an open OS.
finish_stop = """function finishStop(id){
 let s=db.stops.find(x=>String(x.id)===String(id));if(!s||s.end)return;
 const linked=db.orders.find(o=>(String(o.stopId)===String(s.id)||String(o.id)===String(s.orderId))&&o.status!=='Concluída');
 if(linked)return alert('Esta parada possui uma OS em aberto. Conclua o atendimento e o apontamento antes de liberar a máquina.');
 if(!confirm('Confirma que a máquina foi testada e está liberada para operação? Ao confirmar, a sinalização ficará VERDE.'))return;
 const now=new Date().toISOString();s.end=now;s.status='Finalizada';s.machineReleased=true;s.releasedBy=userProfile?.name||cloudUser?.email||'Técnico';s.releasedAt=now;
 const order=db.orders.find(o=>String(o.stopId)===String(s.id)||String(o.id)===String(s.orderId));
 if(order){order.downtimeStartAt=order.downtimeStartAt||s.start;order.downtimeEndAt=now;order.downtimeMinutes=Math.max(0,Math.round((new Date(now)-new Date(order.downtimeStartAt))/60000));}
 save();render();
}"""
s = replace_function(s, "finishStop", finish_stop)

# General OS completion must finalize the linked stop even if machineStopped is stale.
s = s.replace(
    "if(o.machineStopped&&linkedStop&&!linkedStop.end){",
    "if(linkedStop&&!linkedStop.end){",
    1
)
s = s.replace(
    "linkedStop.end=now;linkedStop.status='Finalizada';linkedStop.solution=solution;linkedStop.cause=linkedStop.cause||diagnosis;",
    "linkedStop.end=now;linkedStop.status='Finalizada';linkedStop.solution=solution;linkedStop.cause=linkedStop.cause||diagnosis;linkedStop.machineReleased=true;linkedStop.releasedAt=now;linkedStop.releasedBy=o.technician||o.assignee||userProfile?.name||'Técnico';",
    1
)
if "if(linkedStop&&!linkedStop.end){" not in s:
    raise SystemExit("Não foi possível sincronizar o fechamento de rvtecFinishOrder.")

# Normalize OS status before deciding whether a linked machine may be released.
status_guard = "const linked=db.orders.find(o=>(String(o.stopId)===String(s.id)||String(o.id)===String(s.orderId))&&o.status!=='Concluída');"
status_guard_new = "const linked=db.orders.find(o=>(String(o.stopId)===String(s.id)||String(o.id)===String(s.orderId))&&String(o.status||'').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').trim().toLowerCase()!=='concluida');"
s = s.replace(status_guard, status_guard_new, 1)
finish_guard = "const linked=db.orders.find(o=>(String(o.stopId)===String(s.id)||String(o.id)===String(s.orderId))&&o.status!=='Concluída');"
s = s.replace(finish_guard, status_guard_new, 1)

# General OS completion must find the linked stop by either foreign-key direction.
old_link = "let linkedStop=db.stops.find(s=>String(s.id)===String(o.stopId));"
new_link = "let linkedStop=db.stops.find(s=>String(s.id)===String(o.stopId)||String(s.orderId)===String(o.id));"
if old_link in s:
    s = s.replace(old_link, new_link, 1)
elif new_link not in s:
    raise SystemExit("Busca da parada vinculada em rvtecFinishOrder não localizada.")
s = s.replace(
    "if(linkedStop&&!linkedStop.end){\\n  linkedStop.end=now;",
    "if(linkedStop&&!linkedStop.end){\\n  o.stopId=linkedStop.id;o.machineStopped=true;linkedStop.orderId=o.id;\\n  linkedStop.end=now;",
    1
)
if "if(linkedStop&&!linkedStop.end){\\n  o.stopId=linkedStop.id" not in s:
    raise new Error("Expected escaped newline pattern missing.");


# Editing a stop's end time must not release a machine while its OS is still open.
save_stop_edit = """function saveStopEdit(id){
 let s=db.stops.find(x=>String(x.id)===String(id));if(!s)return;
 let sd=$('editStartDate').value,st=$('editStartTime').value,ed=$('editEndDate').value,et=$('editEndTime').value;
 if(!sd||!st)return alert('Informe a data e a hora de início.');
 let start=sd+'T'+st,end=(ed||et)?(ed+'T'+et):'';
 if((ed&&!et)||(!ed&&et))return alert('Preencha a data e a hora do término.');
 if(end&&new Date(end)<new Date(start))return alert('A hora de parada não pode ser anterior ao início.');
 const linked=db.orders.find(o=>(String(o.stopId)===String(s.id)||String(o.id)===String(s.orderId))&&o.status!=='Concluída');
 if(end&&linked)return alert('Não é possível liberar a máquina: conclua primeiro a OS vinculada.');
 s.start=start;s.end=end?new Date(end).toISOString():null;s.cause=$('editStopCause').value.trim()||s.cause;s.solution=$('editStopSolution').value.trim();
 s.status=s.end?'Finalizada':'Aberta';s.machineReleased=!!s.end;
 if(s.end){s.releasedAt=s.end;s.releasedBy=userProfile?.name||cloudUser?.email||'Técnico';}
 else{delete s.releasedAt;delete s.releasedBy;}
 const order=db.orders.find(o=>String(o.stopId)===String(s.id)||String(o.id)===String(s.orderId));
 if(order){order.downtimeStartAt=start;order.downtimeEndAt=s.end;order.downtimeMinutes=s.end?Math.max(0,Math.round((new Date(s.end)-new Date(start))/60000)):null;}
 editingStopId=null;save();render();
}"""
s = replace_function(s, "saveStopEdit", save_stop_edit)

# The full Apontamento close path must leave release metadata consistent with the stop.
s = s.replace(
    "Object.assign(stop,{machine:o.machine,cause:d.cause,owner:d.technician,solution:d.solution,start:st,end:en,status:'Finalizada',orderId:o.id,source:'APONTAMENTO'});",
    "Object.assign(stop,{machine:o.machine,cause:d.cause,owner:d.technician,solution:d.solution,start:st,end:en,status:'Finalizada',machineReleased:true,releasedAt:en,releasedBy:d.technician,orderId:o.id,source:'APONTAMENTO'});",
    1
)
s = s.replace(
    "if(linkedStop&&!linkedStop.end){linkedStop.end=d.end;linkedStop.status='Finalizada';linkedStop.solution=d.solution;}",
    "if(linkedStop&&!linkedStop.end){linkedStop.end=d.end;linkedStop.status='Finalizada';linkedStop.solution=d.solution;linkedStop.machineReleased=true;linkedStop.releasedAt=d.end;linkedStop.releasedBy=d.technician;}",
    1
)

# Never classify a negative test/solution as confirmed technical memory.
s = s.replace(
    "const validated=/aprovad|normal|funcionando|liberad|testad|produ[cç][aã]o/i.test(d.tests+' '+d.solution);",
    "const validationText=d.tests+' '+d.solution;const rejected=/\\b(não|nao|sem|falhou|reprovad|não foi|nao foi|não está|nao esta)\\b/i.test(validationText);const validated=!rejected&&/\\b(aprovad|normal|funcionando|liberad|testad|produ[cç][aã]o)\\b/i.test(validationText);",
    1
)

# Validate repaired boundaries and state transitions.
if re.search(r'<script>\s*/\* Integração antiga removida:', s, re.I):
    raise SystemExit("Wrapper de script ainda presente.")
if "stop.end=stop.end||now;stop.status='Finalizada'" not in s:
    raise SystemExit("Fechamento da parada vinculada não aplicado.")
if "Esta parada possui uma OS em aberto" not in s:
    raise SystemExit("Bloqueio de liberação prematura não aplicado.")

html.write_text(s, encoding="utf-8")
print("OK: limites HTML/JavaScript corrigidos; OS e parada sincronizadas; liberação prematura bloqueada.")
