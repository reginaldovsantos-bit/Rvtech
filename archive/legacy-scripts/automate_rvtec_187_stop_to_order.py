from pathlib import Path
import sys

p=Path("app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")

# Especialidade é escolhida uma única vez no registro da parada.
old='<div><label>Causa *</label><input id="stopCause" placeholder="Ex.: Falha no inversor"></div>'
new=old+'\n<div><label>Especialidade *</label><select id="stopSpecialty"><option value="">Selecione</option><option value="Elétrica">Elétrica</option><option value="Mecânica">Mecânica</option><option value="Hidráulica">Hidráulica</option><option value="Melhoria">Melhoria</option></select></div>'
if 'id="stopSpecialty"' not in h:
    if old not in h: raise SystemExit("Campo de causa da parada não localizado.")
    h=h.replace(old,new,1)

# Grava especialidade na parada e deriva o turno quando o responsável não tem escala.
old_obj="let owner=$('stopOwner').value,staff=db.staff.find(x=>x.name===owner);let stop={id:Date.now(),machine,cause,owner,notes:$('stopNotes').value,solution:$('stopSolution').value,start,status:'Aberta',end:null,shift:staff?.shift||'',supervisorAlertedAt:null};"
new_obj="let owner=$('stopOwner').value,staff=db.staff.find(x=>x.name===owner),specialty=$('stopSpecialty').value;if(!specialty)return alert('Selecione a especialidade.');let stop={id:Date.now(),machine,cause,specialty,owner,notes:$('stopNotes').value,solution:$('stopSolution').value,start,status:'Aberta',end:null,shift:staff?.shift||rvtecShiftAt(start),supervisorAlertedAt:null};"
if old_obj in h:
    h=h.replace(old_obj,new_obj,1)
elif "let owner=$('stopOwner').value,staff=db.staff.find(x=>x.name===owner),specialty=" not in h:
    raise SystemExit("Objeto atual da parada não localizado.")

# Cria a OS vinculada automaticamente após gravar a parada. A função existente
# verifica stopId e impede duplicidade.
needle="db.stops.unshift(stop);"
start=h.find("function addStop(){")
end=h.find(chr(10)+"function shareSingleStop",start)
if start<0 or end<0: raise SystemExit("Função addStop não localizada.")
block=h[start:end]
if "rvtecCreateOrderFromStop(stop.id)" not in block:
    if block.count(needle)!=1: raise SystemExit(f"Inserção da parada ambígua: {block.count(needle)} ocorrências.")
    block=block.replace(needle,needle+"rvtecCreateOrderFromStop(stop.id);",1)
    h=h[:start]+block+h[end:]

# Limpa o campo após registrar.
old_reset="$('stopCause').value='';$('stopOwner').value='';$('stopNotes').value='';$('stopSolution').value='';"
new_reset="$('stopCause').value='';$('stopSpecialty').value='';$('stopOwner').value='';$('stopNotes').value='';$('stopSolution').value='';"
if old_reset in h: h=h.replace(old_reset,new_reset,1)
elif "$('stopSpecialty').value='';" not in h: raise SystemExit("Limpeza do formulário não localizada.")

# O criador atual já herda stop.specialty; valida a ligação e a idempotência.
for token in ['id="stopSpecialty"',"specialty:stop.specialty||$('orderSpecialty')?.value||'Não definida'","const existing=db.orders.find(o=>String(o.stopId)===String(stop.id))","rvtecCreateOrderFromStop(stop.id)"]:
    if token not in h: raise SystemExit("Validação falhou: "+token)

p.write_text(h,encoding="utf-8")
print("OK: parada registra especialidade e cria automaticamente uma única OS vinculada.")
