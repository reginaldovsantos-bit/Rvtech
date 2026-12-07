from pathlib import Path

p=Path("app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")

# Require specialty once, at the point where the machine stop is registered.
old='<div><label>Causa *</label><input id="stopCause" placeholder="Ex.: Falha no inversor"></div>'
new=old+'\n<div><label>Especialidade *</label><select id="stopSpecialty"><option value="">Selecione</option><option value="Elétrica">Elétrica</option><option value="Mecânica">Mecânica</option><option value="Hidráulica">Hidráulica</option><option value="Melhoria">Melhoria</option></select></div>'
if 'id="stopSpecialty"' not in h:
 if old not in h: raise SystemExit("Campo de causa da parada não localizado.")
 h=h.replace(old,new,1)

# Capture the specialty in the stop record and reset the input after saving.
old_obj="let stop={id:Date.now(),machine,cause,owner,notes:$('stopNotes').value,solution:$('stopSolution').value,start,status:'Aberta',end:null,shift:staff?.shift||'',supervisorAlertedAt:null};"
new_obj="let specialty=$('stopSpecialty').value;if(!specialty)return alert('Selecione a especialidade.');let stop={id:Date.now(),machine,cause,specialty,owner,notes:$('stopNotes').value,solution:$('stopSolution').value,start,status:'Aberta',end:null,shift:staff?.shift||rvtecShiftAt(start),supervisorAlertedAt:null};"
if old_obj in h: h=h.replace(old_obj,new_obj,1)
elif 'specialty,owner,notes:' not in h: raise SystemExit("Objeto de parada não localizado.")
old_reset="$('stopCause').value='';$('stopOwner').value='';$('stopNotes').value='';$('stopSolution').value='';save();"
new_reset="$('stopCause').value='';$('stopSpecialty').value='';$('stopOwner').value='';$('stopNotes').value='';$('stopSolution').value='';save();"
if old_reset in h: h=h.replace(old_reset,new_reset,1)
elif "$('stopSpecialty').value='';" not in h: raise SystemExit("Limpeza do formulário de parada não localizada.")

# Create exactly one linked OS for each new machine stop, without asking the
# operator to open a second form. The helper is idempotent by stopId.
needle="db.stops.unshift(stop);"
if "db.stops.unshift(stop);rvtecCreateOrderFromStop(stop.id);" not in h:
 start=h.find("function addStop(){")
 end=h.find("\\nfunction shareSingleStop",start)
 if start<0 or end<0: raise SystemExit("Função addStop não localizada com limite seguro.")
 block=h[start:end]
 if block.count(needle)!=1: raise SystemExit(f"Esperada uma inserção dentro de addStop; encontradas {block.count(needle)}.")
 h=h[:start]+block.replace(needle,"db.stops.unshift(stop);rvtecCreateOrderFromStop(stop.id);",1)+h[end:]

# The linked OS inherits the specialty and requester from the stop record.
old_order="const o={id:Date.now(),stopId:stop.id,machine:stop.machine,priority:'Alta',requester:stop.owner||'',area:'Não definida',desc:'Atendimento da parada: '+stop.cause,status:'Aberta',created,shift,escalationMinutes:15,acknowledgedAt:null,assignee:null,startedAt:null,finished:null,diagnosis:'',parts:'',workDone:'',history:[]};"
new_order="const o={id:Date.now(),stopId:stop.id,machine:stop.machine,specialty:stop.specialty||'Não definida',priority:'Alta',requester:stop.owner||'',area:'Não definida',desc:stop.cause,status:'Aberta',created,shift,escalationMinutes:15,acknowledgedAt:null,assignee:null,startedAt:null,finished:null,diagnosis:'',parts:'',workDone:'',history:[]};"
if old_order in h: h=h.replace(old_order,new_order,1)
elif "specialty:stop.specialty||'Não definida'" not in h: raise SystemExit("Criador de OS vinculada não localizado.")

# Ensure the stop-to-order relation is persisted before UI navigation.
for token in ["id=\"stopSpecialty\"","rvtecCreateOrderFromStop(stop.id)","specialty:stop.specialty||'Não definida'","stopId:stop.id"]:
 if token not in h: raise SystemExit("Validação falhou: "+token)

p.write_text(h,encoding="utf-8")
print("OK: parada gera OS vinculada automaticamente; especialidade, máquina, causa, responsável, turno e horário são herdados; helper evita duplicidade.")
