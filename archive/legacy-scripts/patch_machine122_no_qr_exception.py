#!/usr/bin/env python3
"""Add supervisor-authorized no-QR exception and explicit OS labeling for pilot 122."""
from pathlib import Path
import sys

JS = r"""
<script id="rvtec-machine122-no-qr-exception">
(function(){
 const PILOT='122';
 function machineFor(o){return (db.machines||[]).find(m=>String(m.id)===String(o?.machine));}
 function isPilot(o){
  const m=machineFor(o); if(!m)return false;
  return [m.id,m.code,m.name,m.number,m.machineNumber].some(v=>String(v||'').trim()==='122');
 }
 function hasQr(o){return o.qrAttendanceMode==='qr_code'&&!!o.qrPresenceConfirmed;}
 function modal(reasonDefault){
  return new Promise(resolve=>{
   const old=document.getElementById('rvtecNoQrModal');if(old)old.remove();
   const wrap=document.createElement('div');wrap.id='rvtecNoQrModal';
   wrap.style.cssText='position:fixed;inset:0;z-index:99999;background:#0009;display:flex;align-items:center;justify-content:center;padding:16px';
   wrap.innerHTML='<div style="background:#fff;color:#111;width:min(460px,100%);padding:20px;border-radius:14px;box-shadow:0 10px 40px #0005"><h2 style="margin:0 0 8px;color:#9a3412">ABERTURA POR SENHA — SEM QR CODE</h2><p>Autorização obrigatória do supervisor para a máquina 122.</p><label>Motivo da ausência do QR Code</label><textarea id="rvtecNoQrReason" rows="2" style="width:100%;box-sizing:border-box" placeholder="Informe o motivo"></textarea><label>E-mail do supervisor</label><input id="rvtecNoQrEmail" type="email" autocomplete="username" style="width:100%;box-sizing:border-box"><label>Senha do supervisor</label><input id="rvtecNoQrPassword" type="password" autocomplete="current-password" style="width:100%;box-sizing:border-box"><p id="rvtecNoQrError" style="color:#b91c1c"></p><div style="display:flex;gap:8px;justify-content:flex-end"><button id="rvtecNoQrCancel" type="button">Cancelar</button><button id="rvtecNoQrConfirm" type="button" style="background:#9a3412;color:white">Autorizar sem QR</button></div></div>';
   document.body.appendChild(wrap);
   const done=v=>{wrap.remove();resolve(v);};
   wrap.querySelector('#rvtecNoQrCancel').onclick=()=>done(null);
   wrap.querySelector('#rvtecNoQrConfirm').onclick=async()=>{
    const reason=wrap.querySelector('#rvtecNoQrReason').value.trim();
    const email=wrap.querySelector('#rvtecNoQrEmail').value.trim();
    const password=wrap.querySelector('#rvtecNoQrPassword').value;
    const error=wrap.querySelector('#rvtecNoQrError');
    if(!reason||!email||!password){error.textContent='Preencha motivo, e-mail e senha do supervisor.';return;}
    const btn=wrap.querySelector('#rvtecNoQrConfirm');btn.disabled=true;error.textContent='Validando autorização...';
    let secondary=null;
    try{
     if(window.RVTEC_HTML_PREVIEW)throw new Error('Autorização segura disponível somente no aplicativo conectado ao Firebase.');
     secondary=firebase.initializeApp(firebaseConfig,'rvtecNoQrSupervisor-'+Date.now());
     const cred=await secondary.auth().signInWithEmailAndPassword(email,password);
     const snap=await rvtecStore.collection('rvtec_users').doc(cred.user.uid).get();
     if(!snap.exists)throw new Error('Supervisor sem perfil cadastrado no RVTEC.');
     const profile=snap.data();
     if(profile.active!==true||!['supervisor','admin'].includes(String(profile.role||'')))throw new Error('A conta informada não possui perfil ativo de supervisor/administrador.');
     const result={reason,supervisorName:profile.name||email,supervisorEmail:email,supervisorUid:cred.user.uid,authorizedAt:new Date().toISOString()};
     await secondary.auth().signOut();await secondary.delete();secondary=null;
     done(result);
    }catch(e){
     if(secondary){try{await secondary.auth().signOut();await secondary.delete();}catch(_){}}
     error.textContent=e.message||'Não foi possível validar o supervisor.';btn.disabled=false;
    }
   };
  });
 }
 async function authorize(o){
  const result=await modal();
  if(!result)return false;
  const now=new Date().toISOString();
  o.qrAttendanceMode='password';
  o.qrException={...result,technicianName:userProfile?.name||cloudUser?.email||'Não identificado',technicianUid:cloudUser?.uid||null,requestedAt:now};
  o.qrPresenceConfirmed=false;
  rvtecOrderLog(o,'ABERTURA POR SENHA','Máquina 122 • OS #'+String(o.id).slice(-5)+' • Supervisor: '+result.supervisorName+' • Técnico: '+o.qrException.technicianName+' • Motivo: '+result.reason+' • Data/hora: '+new Date(now).toLocaleString('pt-BR'));
  return true;
 }
 const start=window.rvtecStartFromApontamento;
 if(typeof start==='function')window.rvtecStartFromApontamento=async function(id){
  const o=(db.orders||[]).find(x=>String(x.id)===String(id));
  if(o&&isPilot(o)&&!hasQr(o)&&o.qrAttendanceMode!=='password'){
   if(!await authorize(o))return;
   save();
  }
  return start.apply(this,arguments);
 };
 const close=window.rvtecCloseSimpleOrder;
 if(typeof close==='function')window.rvtecCloseSimpleOrder=async function(id){
  const o=(db.orders||[]).find(x=>String(x.id)===String(id));
  if(o&&isPilot(o)&&!hasQr(o)&&o.qrAttendanceMode!=='password'){
   if(!await authorize(o))return;
   save();
  }
  return close.apply(this,arguments);
 };
 const render=window.rvtecRenderApontamentos;
 if(typeof render==='function')window.rvtecRenderApontamentos=function(){
  render.apply(this,arguments);
  document.querySelectorAll('.rvtec-ap-card').forEach(card=>{
   const id=card.id.replace('rvtec-ap-','');
   const o=(db.orders||[]).find(x=>String(x.id)===id);
   if(o?.qrAttendanceMode==='password'&&!card.querySelector('.rvtec-no-qr-badge')){
    const badge=document.createElement('div');badge.className='rvtec-no-qr-badge';
    badge.style.cssText='margin:8px 0;padding:9px 12px;border:2px solid #b45309;background:#fff7ed;color:#9a3412;border-radius:8px;font-weight:900;text-align:center';
    badge.textContent='ATENDIMENTO SEM QR CODE';
    const title=card.querySelector('h3');if(title)title.insertAdjacentElement('afterend',badge);
    const detail=document.createElement('div');detail.style.cssText='font-size:12px;color:#7c2d12;margin:4px 0 8px';
    detail.textContent='Técnico: '+(o.qrException?.technicianName||'Não informado')+' • Supervisor: '+(o.qrException?.supervisorName||'Não informado')+' • Motivo: '+(o.qrException?.reason||'Não informado');
    badge.insertAdjacentElement('afterend',detail);
   }
  });
 };
})();
</script>
"""

def main():
    if len(sys.argv)!=2: raise SystemExit("Uso: patch_machine122_no_qr_exception.py <index.html>")
    p=Path(sys.argv[1]); html=p.read_text(encoding='utf-8')
    if 'id="rvtec-machine122-no-qr-exception"' in html:
        print("OK: exceção sem QR já aplicada."); return
    for token in ["function rvtecStartFromApontamento(id)","function rvtecCloseSimpleOrder(id)","function rvtecRenderApontamentos()","function rvtecOrderLog(o,event,detail)"]:
        if token not in html: raise SystemExit("ERRO: função base não encontrada: "+token)
    pos=html.rfind("</body>")
    if pos<0: raise SystemExit("ERRO: </body> não encontrado.")
    html=html[:pos]+JS+"\n"+html[pos:]
    for token in ["ATENDIMENTO SEM QR CODE","signInWithEmailAndPassword","rvtec_users","supervisorUid","rvtecNoQrReason"]:
        if token not in html: raise SystemExit("ERRO: implementação incompleta: "+token)
    p.write_text(html,encoding='utf-8')
    print("OK: exceção sem QR com autenticação Firebase de supervisor e identificação visual.")

if __name__=="__main__": main()
