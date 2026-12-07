from pathlib import Path
import sys

JS = r"""
<script id="rvtec-machine-qr-os-password">
(function(){
 const isSupervisor=()=>['supervisor','admin'].includes(String(userProfile?.role||'').toLowerCase());
 const machineById=id=>(db.machines||[]).find(m=>String(m.id)===String(id));
 const is122=m=>!!m&&[m.id,m.code,m.name,m.number,m.machineNumber].some(v=>String(v||'').trim()==='122');
 const canQr=m=>!!m?.qrOsEnabled&&!is122(m);
 const escapeHtml=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function addMachineQrControl(){
  const m=machineById(rvtecSelectedMachineId); if(!m||is122(m))return;
  const host=document.getElementById('rvtecMachineQrPreview'); if(!host)return;
  let panel=document.getElementById('rvtecQrOsPermission');
  if(!panel){panel=document.createElement('div');panel.id='rvtecQrOsPermission';panel.style.cssText='flex-basis:100%;padding:10px;border:1px solid var(--line);border-radius:10px';host.appendChild(panel);}
  if(isSupervisor()){
   panel.innerHTML='<label style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="rvtecQrOsEnabled" '+(m.qrOsEnabled?'checked':'')+'> Supervisor: usar QR Code para abrir OS nesta máquina</label><small class="muted">Desmarcado: não permite abertura por QR Code nem alternativa por senha.</small>';
   panel.querySelector('#rvtecQrOsEnabled').onchange=e=>{m.qrOsEnabled=!!e.target.checked;m.qrOsPermissionUpdatedAt=new Date().toISOString();m.qrOsPermissionUpdatedBy=userProfile?.name||cloudUser?.email||'Supervisor';save();if(typeof rvtecRenderMachineDossier==='function'){const q=document.getElementById('rvtecMachineQrPreview');if(q)q.dataset.machineId='';rvtecRenderMachineDossier();}};
  }else{
   panel.innerHTML='<small class="muted">Abertura de OS por QR Code: '+(m.qrOsEnabled?'HABILITADA PELO SUPERVISOR':'NÃO HABILITADA')+'</small>';
  }
  if(m.qrOsEnabled){
   const btn=document.createElement('button');btn.type='button';btn.className='secondary';btn.textContent='Acessar por senha';btn.onclick=()=>rvtecOpenOsByPassword(m.id);panel.appendChild(btn);
  }
 }
 const originalRender=window.rvtecRenderMachineDossier;
 if(typeof originalRender==='function')window.rvtecRenderMachineDossier=function(){const r=originalRender.apply(this,arguments);addMachineQrControl();return r;};
 const originalUrl=window.rvtecMachineDossierUrl;
 if(typeof originalUrl==='function')window.rvtecMachineDossierUrl=function(m){const u=new URL(originalUrl(m),location.href);if(canQr(m))u.searchParams.set('rvtecOpenOS','1');return u.toString();};
 window.rvtecOpenOsByPassword=async function(machineId){
  const m=machineById(machineId);if(!m||is122(m)||!m.qrOsEnabled)return alert('Esta máquina não está autorizada pelo supervisor para abertura por QR Code/senha.');
  const auth=firebase?.auth?.();const current=auth?.currentUser;
  if(!current||!current.email)return alert('Faça login no RVTEC para continuar.');
  const password=prompt('Confirme sua senha do RVTEC para abrir a OS sem QR Code:');
  if(password===null)return;
  if(!password)return alert('Informe sua senha.');
  try{
   const credential=firebase.auth.EmailAuthProvider.credential(current.email,password);
   await current.reauthenticateWithCredential(credential);
  }catch(e){return alert('Senha não validada. A OS não foi aberta.');}
  window.rvtecOpenMachineApontamento(machineId);
  const o=(db.orders||[]).find(x=>x.status!=='Concluída'&&String(x.machine)===String(machineId));
  if(!o)return alert('Não foi possível localizar a OS aberta para esta máquina.');
  o.accessMethod='senha';o.accessMethodAt=new Date().toISOString();o.accessMethodBy=userProfile?.name||current.email;o.accessReason='QR Code indisponível, danificado ou não legível';
  rvtecOrderLog(o,'ABERTURA POR SENHA — QR CODE NÃO UTILIZADO', 'Técnico: '+o.accessMethodBy+' • Motivo: '+o.accessReason+' • '+new Date(o.accessMethodAt).toLocaleString('pt-BR'));
  save();rvtecRenderOrders();alert('OS aberta por senha. O método ficou registrado na própria ordem.');
 };
 function activateQrOs(){
  const params=new URLSearchParams(location.search),id=params.get('rvtecMachine');
  if(!id||params.get('rvtecOpenOS')!=='1')return;
  const m=machineById(id);if(!m||is122(m)||!m.qrOsEnabled)return;
  if(!cloudUser||!userProfile)return;
  if(window.__rvtecQrOsActivated===String(m.id))return;
  window.__rvtecQrOsActivated=String(m.id);
  window.rvtecOpenMachineApontamento(m.id);
  const o=(db.orders||[]).find(x=>x.status!=='Concluída'&&String(x.machine)===String(m.id));
  if(o){o.accessMethod='qr';o.accessMethodAt=new Date().toISOString();o.accessMethodBy=userProfile?.name||cloudUser?.email||'Técnico';rvtecOrderLog(o,'ABERTURA POR QR CODE','Técnico: '+o.accessMethodBy+' • '+new Date(o.accessMethodAt).toLocaleString('pt-BR'));save();rvtecRenderOrders();}
 }
 const timer=setInterval(activateQrOs,500);
 const renderOrders=window.rvtecRenderOrders;
 if(typeof renderOrders==='function')window.rvtecRenderOrders=function(){
  const r=renderOrders.apply(this,arguments);
  document.querySelectorAll('.rvtec-os-quick').forEach(el=>{
   const card=el.closest('[id^="rvtec-os-"]');if(!card)return;
   const id=card.id.replace('rvtec-os-','');const o=(db.orders||[]).find(x=>String(x.id)===id);
   if(o?.accessMethod&&!el.querySelector('.rvtec-access-method')){
    const span=document.createElement('span');span.className='rvtec-access-method';span.textContent=o.accessMethod==='senha'?'ABERTURA POR SENHA':'ABERTURA POR QR CODE';span.style.cssText='font-weight:700;color:'+(o.accessMethod==='senha'?'#b45309':'#15803d');el.appendChild(span);
   }
  });
  return r;
 };
})();
</script>
"""

p=Path("app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")
if 'id="rvtec-machine-qr-os-password"' not in h:
 pos=h.rfind("</body>")
 if pos<0: raise SystemExit("Não encontrou </body>.")
 h=h[:pos]+JS+"\n"+h[pos:]
for token in ['rvtec-machine-qr-os-password','qrOsEnabled','ABERTURA POR SENHA','ABERTURA POR QR CODE','reauthenticateWithCredential']:
 if token not in h: raise SystemExit("Validação falhou: "+token)
p.write_text(h,encoding="utf-8")
print("OK: permissão QR por máquina, fallback autenticado por senha e registro do método na OS; máquina 122 preservada.")
