from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
bt=chr(96)
ds=chr(36)+"{"
def rep(old,new,label):
 global s
 n=s.count(old)
 if n!=1: raise SystemExit(f"{label}: esperado 1 trecho, encontrado {n}")
 s=s.replace(old,new,1)
rep('<h2>Máquinas</h2><div class="panel"><h3>Cadastrar máquina</h3><div class="formgrid">',
    '<h2>Máquinas</h2><div class="panel" id="machineAdminPanel"><h3>Cadastrar máquina</h3><div class="formgrid">','painel admin')
rep('<div><label>Responsável</label><input id="mOwner" placeholder="Nome do responsável"></div>',
    '<div><label>Responsável técnico</label><input id="mOwner" placeholder="Nome do responsável técnico"></div>\n<div id="mSupervisorField"><label>Supervisor responsável</label><select id="mSupervisor"><option value="">Carregando supervisores...</option></select><small class="muted">Definido pelo administrador entre os usuários ativos com perfil Supervisor.</small></div>','campo')
needle="let cloudUser=null, userProfile=null, cloudBusy=false, cloudReady=false, cloudPushQueued=false;"
helpers="""
let rvtecSupervisors=[];
let rvtecSupervisorLoadState='idle';
async function rvtecLoadSupervisorOptions(){
 rvtecSupervisors=[];
 if(userProfile?.role!=='admin'||!cloudUser||window.RVTEC_HTML_PREVIEW===true){rvtecSupervisorLoadState='unavailable';rvtecRenderSupervisorFields();return;}
 rvtecSupervisorLoadState='loading';rvtecRenderSupervisorFields();
 try{
  const snap=await rvtecStore.collection('rvtec_users').where('role','==','supervisor').get();
  rvtecSupervisors=snap.docs.filter(d=>d.data().active===true).map(d=>({uid:d.id,name:d.data().name||d.data().email||'Supervisor',email:d.data().email||''})).sort((x,y)=>x.name.localeCompare(y.name,'pt-BR'));
  rvtecSupervisorLoadState='ready';
 }catch(e){rvtecSupervisorLoadState='error';rvtecSupervisors=[];console.error('Falha ao carregar supervisores ativos:',e);setCloudStatus('Nuvem conectada • falha ao carregar supervisores');}
 rvtecRenderSupervisorFields();
}
function rvtecSupervisorOptions(selected=''){
 const label=rvtecSupervisorLoadState==='loading'?'Carregando supervisores...':rvtecSupervisorLoadState==='error'?'Erro ao carregar supervisores':rvtecSupervisorLoadState==='ready'&&!rvtecSupervisors.length?'Nenhum supervisor ativo cadastrado':'Selecione um supervisor';
 return '<option value="">'+label+'</option>'+rvtecSupervisors.map(x=>'<option value="'+esc(x.uid)+'" '+(x.uid===selected?'selected':'')+'>'+esc(x.name)+(x.email?' • '+esc(x.email):'')+'</option>').join('');
}
function rvtecRenderSupervisorFields(){
 const field=$('mSupervisorField'),select=$('mSupervisor'),panel=$('machineAdminPanel'),admin=userProfile?.role==='admin';
 if(field)field.style.display=admin?'':'none';if(panel)panel.style.display=admin?'':'none';
 if(select){select.innerHTML=rvtecSupervisorOptions();select.disabled=!admin||rvtecSupervisorLoadState!=='ready'||!rvtecSupervisors.length;}
}
function rvtecRequireSupervisor(selectId){
 if(userProfile?.role!=='admin'){alert('Somente o administrador pode cadastrar ou alterar máquinas e definir o supervisor.');return null;}
 if(rvtecSupervisorLoadState!=='ready'){alert(rvtecSupervisorLoadState==='error'?'Não foi possível consultar os supervisores no Firebase. Verifique a conexão e tente novamente.':'Aguarde o carregamento da lista de supervisores.');return null;}
 const uid=$(selectId)?.value||'',selected=rvtecSupervisors.find(x=>x.uid===uid);
 if(!selected){alert(rvtecSupervisors.length?'Selecione um supervisor ativo para esta máquina.':'Não há supervisor ativo cadastrado. Cadastre um usuário com perfil Supervisor antes de salvar a máquina.');return null;}
 return selected;
}
"""
rep(needle,needle+"\n"+helpers,'helpers')
rep("$('newUserName').value='';$('newUserEmail').value='';$('newUserPassword').value='';msg.textContent='Usuário cadastrado. O acesso já está liberado.';",
    "$('newUserName').value='';$('newUserEmail').value='';$('newUserPassword').value='';msg.textContent='Usuário cadastrado. O acesso já está liberado.';if(role==='supervisor')await rvtecLoadSupervisorOptions();",'refresh cadastro')
rep("userProfile=await ensureProfile(user);\n  rvtecLoadUserData(user.uid,userProfile.role);",
    "userProfile=await ensureProfile(user);\n  rvtecLoadUserData(user.uid,userProfile.role);\n  await rvtecLoadSupervisorOptions();",'login')
rep("function editMachine(id){editingMachineId=id;render()}",
    "function editMachine(id){if(userProfile?.role!=='admin')return alert('Somente o administrador pode alterar o cadastro de máquinas.');if(rvtecSupervisorLoadState!=='ready')return alert('Aguarde a consulta dos supervisores antes de editar.');editingMachineId=id;render()}",'edit permission')
rep("function saveMachineEdit(id){let m=db.machines.find(x=>x.id===id);if(!m)return;let name=$('editMName').value.trim(),hours=Number($('editMHours').value);if(!name)return alert('Informe o nome da máquina.');if(!hours||hours<1||hours>24)return alert('Informe as horas programadas por dia (de 1 a 24).');m.name=name;m.sector=$('editMSector').value.trim();m.code=$('editMCode').value.trim();m.owner=$('editMOwner').value.trim();m.kgH=Math.max(0,Number($('editMKgH').value)||0);m.hoursDay=hours;editingMachineId=null;save()}",
    "function saveMachineEdit(id){if(userProfile?.role!=='admin')return alert('Somente o administrador pode alterar máquinas.');let m=db.machines.find(x=>x.id===id);if(!m)return;let name=$('editMName').value.trim(),hours=Number($('editMHours').value);if(!name)return alert('Informe o nome da máquina.');if(!hours||hours<1||hours>24)return alert('Informe as horas programadas por dia (de 1 a 24).');const supervisor=rvtecRequireSupervisor('editMSupervisor');if(!supervisor)return;m.name=name;m.sector=$('editMSector').value.trim();m.code=$('editMCode').value.trim();m.owner=$('editMOwner').value.trim();m.supervisorUid=supervisor.uid;m.supervisorName=supervisor.name;m.kgH=Math.max(0,Number($('editMKgH').value)||0);m.hoursDay=hours;editingMachineId=null;save()}",'save edit')
old_del="function deleteMachine(id){let m=db.machines.find(x=>x.id===id);if(!m)return;if(!confirm("+bt+"Excluir a máquina "+ds+"m.name}? O histórico de paradas, ordens e diagnósticos será preservado."+bt+"))return;db.machines=db.machines.filter(x=>x.id!==id);save()}"
new_del="function deleteMachine(id){if(userProfile?.role!=='admin')return alert('Somente o administrador pode excluir máquinas.');let m=db.machines.find(x=>x.id===id);if(!m)return;if(!confirm("+bt+"Excluir a máquina "+ds+"m.name}? O histórico de paradas, ordens e diagnósticos será preservado."+bt+"))return;db.machines=db.machines.filter(x=>x.id!==id);save()}"
rep(old_del,new_del,'delete permission')
old_add="function addMachine(){let name=$('mName').value.trim(),hours=Number($('mHoursDay').value);if(!name)return alert('Informe o nome da máquina.');if(!hours||hours<1||hours>24)return alert('Informe as horas programadas por dia (de 1 a 24).');db.machines.push({id:Date.now(),name,sector:$('mSector').value,code:$('mCode').value,owner:$('mOwner').value,kgH:Math.max(0,Number($('mKgH').value)||0),hoursDay:hours});['mName','mSector','mCode','mOwner','mKgH'].forEach(x=>$(x).value='');$('mHoursDay').value='24';save()}"
new_add="function addMachine(){if(userProfile?.role!=='admin')return alert('Somente o administrador pode cadastrar máquinas e definir o supervisor.');let name=$('mName').value.trim(),hours=Number($('mHoursDay').value);if(!name)return alert('Informe o nome da máquina.');if(!hours||hours<1||hours>24)return alert('Informe as horas programadas por dia (de 1 a 24).');const supervisor=rvtecRequireSupervisor('mSupervisor');if(!supervisor)return;db.machines.push({id:Date.now(),name,sector:$('mSector').value,code:$('mCode').value,owner:$('mOwner').value,supervisorUid:supervisor.uid,supervisorName:supervisor.name,kgH:Math.max(0,Number($('mKgH').value)||0),hoursDay:hours});['mName','mSector','mCode','mOwner','mKgH'].forEach(x=>$(x).value='');if($('mSupervisor'))$('mSupervisor').value='';$('mHoursDay').value='24';save()}"
rep(old_add,new_add,'add machine')
rep("applyRvtecSettings();renderSettings();\n['stopMachine'",
    "applyRvtecSettings();renderSettings();rvtecRenderSupervisorFields();\n['stopMachine'",'render')
oldfrag='<label>Responsável</label><input id="editMOwner" value="'+ds+"esc(m.owner||'')"+'"><label>Produção / peso (kg/h)</label>'
newfrag='<label>Responsável técnico</label><input id="editMOwner" value="'+ds+"esc(m.owner||'')"+'">'+ds+"userProfile?.role==='admin'?"+bt+'<label>Supervisor responsável</label><select id="editMSupervisor">'+ds+"rvtecSupervisorOptions(m.supervisorUid||'')"+bt+'</select>'+bt+':'+bt+'<div class="muted">Supervisor: '+ds+"esc(m.supervisorName||'Não definido')"+bt+'</div>'+bt+'<label>Produção / peso (kg/h)</label>'
rep(oldfrag,newfrag,'field edit')
rep(ds+"esc(m.owner||'Sem responsável')} • "+ds+"Number(m.kgH||0)>0?",
    ds+"esc(m.owner||'Sem responsável técnico')} • Supervisor: "+ds+"esc(m.supervisorName||'Não definido')} • "+ds+"Number(m.kgH||0)>0?",'supervisor label')
oldbtn='<button class="secondary" onclick="editMachine('+ds+'m.id)">Editar</button><button class="secondary" onclick="deleteMachine('+ds+'m.id)">Excluir</button>'
newbtn=ds+"userProfile?.role==='admin'?"+bt+oldbtn+bt+":''"
rep(oldbtn,newbtn,'admin actions')
p.write_text(s,encoding="utf-8")
print("PATCH OK")
