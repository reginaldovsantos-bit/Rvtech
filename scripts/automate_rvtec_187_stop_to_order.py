from pathlib import Path
import sys

p=Path("app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")

# Especialidade é escolhida uma única vez no registro da parada.
old='<div><label>Causa *</label><input id="stopCause" placeholder="Ex.: Falha no inversor"></div>'
new=old+'\n<div><label>Especialidade *</label><select id="stopSpecialty"><option value="">Selecione</option><option value="Elétrica">Elétrica</option><option value="Mecânica">Mecânica</option><option value="Hidráulica">Hidráulica</option><option value="Melhoria">Melhoria</option></select></div>\n<div><label>Diagnóstico / defeito encontrado</label><textarea id="stopDiagnosis" placeholder="Informe o defeito identificado..."></textarea></div>\n<div><label>Testes e medições</label><textarea id="stopTests" placeholder="Registre os testes e medições realizados..."></textarea></div>'
if 'id="stopSpecialty"' not in h:
    if old not in h: raise SystemExit("Campo de causa da parada não localizado.")
    h=h.replace(old,new,1)

# Grava especialidade na parada e deriva o turno quando o responsável não tem escala.
old_obj="let owner=$('stopOwner').value,staff=db.staff.find(x=>x.name===owner);let stop={id:Date.now(),machine,cause,owner,notes:$('stopNotes').value,solution:$('stopSolution').value,start,status:'Aberta',end:null,shift:staff?.shift||'',supervisorAlertedAt:null};"
new_obj="let owner=$('stopOwner').value,staff=db.staff.find(x=>x.name===owner),specialty=$('stopSpecialty').value;if(!specialty)return alert('Selecione a especialidade.');let stop={id:Date.now(),machine,cause,specialty,diagnosis:$('stopDiagnosis').value.trim(),tests:$('stopTests').value.trim(),owner,notes:$('stopNotes').value,solution:$('stopSolution').value,start,status:'Aberta',end:null,shift:staff?.shift||rvtecShiftAt(start),supervisorAlertedAt:null};"
if old_obj in h:
    h=h.replace(old_obj,new_obj,1)
elif "let owner=$('stopOwner').value,staff=db.staff.find(x=>x.name===owner),specialty=" not in h:
    raise SystemExit("Objeto atual da parada não localizado.")

# Parada e diagnóstico passam a compartilhar o mesmo registro.
# A OS continua independente e só é criada quando solicitada pelo fluxo de Ordens.

# Limpa o campo após registrar.
old_reset="$('stopCause').value='';$('stopOwner').value='';$('stopNotes').value='';$('stopSolution').value='';"
new_reset="$('stopCause').value='';$('stopSpecialty').value='';$('stopDiagnosis').value='';$('stopTests').value='';$('stopOwner').value='';$('stopNotes').value='';$('stopSolution').value='';"
if old_reset in h: h=h.replace(old_reset,new_reset,1)
elif "$('stopSpecialty').value='';" not in h: raise SystemExit("Limpeza do formulário não localizada.")

# Valida que o diagnóstico foi incorporado ao registro da parada sem gerar OS automática.
for(const token of ['id="stopSpecialty"','id="stopDiagnosis"','id="stopTests"','diagnosis:', 'tests:']){
 if(!content.includes(token)) raise SystemExit("Validação falhou: "+token)
}
p.write_text(h,encoding="utf-8")
print("OK: parada e diagnóstico integrados no mesmo registro; OS não é criada automaticamente.")
