#!/usr/bin/env python3
"""Make the Machine 122 QR open a real OS creation/consultation choice."""
from pathlib import Path
import sys

PATCH = r"""
<script id="rvtec-machine122-qr-open-os">
(function(){
  const params=new URLSearchParams(location.search);
  const qrMachineId=params.get('rvtecMachine');
  if(!qrMachineId)return;
  let qrHandled=false;
  const baseOpen=window.rvtecOpenMachineApontamento;
  function machineById(id){const machines=(typeof db!=='undefined'&&Array.isArray(db.machines))?db.machines:(window.db?.machines||[]);return machines.find(m=>String(m.id)===String(id));}
  function is122(m){return !!m && [m.id,m.code,m.name,m.number,m.machineNumber].some(v=>String(v||'').trim()==='122'||/(^|[^0-9])122([^0-9]|$)/.test(String(v||'')));}
  function closeModal(){document.getElementById('rvtecQrOsModal')?.remove();}
  function openOrders(){
    closeModal();
    if(typeof window.tab==='function')window.tab('ordens');
    if(typeof window.rvtecRenderOrders==='function')window.rvtecRenderOrders();
  }
  function openModal(machine){
    if(document.getElementById('rvtecQrOsModal'))return;
    const modal=document.createElement('div');
    modal.id='rvtecQrOsModal';
    modal.style.cssText='position:fixed;inset:0;z-index:999999;background:#000b;display:flex;align-items:center;justify-content:center;padding:16px;overflow:auto';
    modal.innerHTML='<div style="background:var(--card,#fff);color:var(--text,#111);width:min(100%,460px);border-radius:16px;padding:20px;box-shadow:0 12px 40px #0005"><h2 style="margin:0 0 6px">RVTEC — MÁQUINA 122</h2><p style="margin:0 0 16px">Máquina identificada pelo QR Code.</p><button id="rvtecQrNew" style="width:100%;padding:14px;margin-bottom:10px;font-weight:700">ABRIR NOVA OS</button><button id="rvtecQrConsult" style="width:100%;padding:12px;margin-bottom:16px">CONSULTAR OS EXISTENTE</button><div id="rvtecQrNewForm" style="display:none"><label for="rvtecQrSpecialty">Especialidade *</label><select id="rvtecQrSpecialty" style="width:100%;padding:12px;margin:6px 0 12px"><option value="">Selecione</option><option>Elétrica</option><option>Mecânica</option><option>Hidráulica</option><option>Melhoria</option></select><label for="rvtecQrCause">Descrição do defeito *</label><textarea id="rvtecQrCause" rows="3" style="width:100%;padding:12px;margin:6px 0 12px" placeholder="Descreva o problema encontrado"></textarea><div style="display:flex;gap:8px"><button id="rvtecQrCancel" style="flex:1;padding:12px">VOLTAR</button><button id="rvtecQrConfirm" style="flex:1;padding:12px;font-weight:700">CONFIRMAR OS</button></div></div><button id="rvtecQrClose" style="width:100%;padding:10px;margin-top:12px">FECHAR</button></div>';
    document.body.appendChild(modal);
    modal.querySelector('#rvtecQrNew').onclick=()=>{modal.querySelector('#rvtecQrNewForm').style.display='block';modal.querySelector('#rvtecQrNew').style.display='none';modal.querySelector('#rvtecQrConsult').style.display='none';modal.querySelector('#rvtecQrCause').focus();};
    modal.querySelector('#rvtecQrCancel').onclick=()=>{modal.querySelector('#rvtecQrNewForm').style.display='none';modal.querySelector('#rvtecQrNew').style.display='block';modal.querySelector('#rvtecQrConsult').style.display='block';};
    modal.querySelector('#rvtecQrClose').onclick=closeModal;
    modal.querySelector('#rvtecQrConsult').onclick=()=>{
      const existing=(db.orders||[]).filter(o=>String(o.machine)===String(machine.id)&&o.status!=='Concluída');
      closeModal();
      if(existing.length){if(typeof window.tab==='function')window.tab('ordens');if(typeof window.rvtecRenderOrders==='function')window.rvtecRenderOrders();}
      else alert('Não há OS em aberto para a máquina 122.');
    };
    modal.querySelector('#rvtecQrConfirm').onclick=()=>{
      if(typeof window.canEditData==='function'&&!window.canEditData()){alert('Seu perfil não tem permissão para abrir OS.');return;}
      const specialty=modal.querySelector('#rvtecQrSpecialty').value;
      const cause=modal.querySelector('#rvtecQrCause').value.trim();
      if(!specialty||!cause){alert('Informe a especialidade e a descrição do defeito.');return;}
      const now=new Date().toISOString();
      const activeStop=(db.stops||[]).find(s=>String(s.machine)===String(machine.id)&&!s.end);
      const stop={id:Date.now(),machine:machine.id,cause,specialty,owner:userProfile?.name||cloudUser?.email||'',notes:'Abertura iniciada pelo QR Code da máquina 122',solution:'',start:now,status:'Aberta',end:null,shift:rvtecShiftAt(now),orderId:null};
      if(!activeStop)db.stops.unshift(stop);
      const order={id:Date.now()+1,machine:machine.id,stopId:activeStop?null:stop.id,specialty,priority:'Alta',requester:userProfile?.name||cloudUser?.email||'',area:machine.sector||'Não definida',desc:cause,status:'Aberta',created:now,shift:rvtecShiftAt(now),escalationMinutes:15,acknowledgedAt:null,assignee:null,technician:null,startedAt:null,finished:null,diagnosis:'',parts:'',workDone:'',history:[],qrAttendanceMode:'qr_code',qrPresenceConfirmed:true,qrPresenceAt:now,qrOrigin:{method:'QR_CODE',machineId:String(machine.id),machineLabel:'122',openedAt:now}};
      if(!activeStop)stop.orderId=order.id;
      if(typeof window.rvtecOrderLog==='function')window.rvtecOrderLog(order,'OS ABERTA PELO QR CODE','Máquina 122 • Especialidade: '+specialty+' • Defeito: '+cause);
      db.orders.unshift(order);
      if(typeof window.save==='function')window.save();
      closeModal();
      if(typeof window.tab==='function')window.tab('ordens');
      if(typeof window.rvtecRenderOrders==='function')window.rvtecRenderOrders();
      alert('OS #'+String(order.id).slice(-5)+' aberta e vinculada à máquina 122.');
    };
  }
  function waitForMachine(){
    let tries=0;
    const timer=setInterval(()=>{
      tries++;
      const m=machineById(qrMachineId);
      if(m&&is122(m)&&Array.isArray(db.orders)&&Array.isArray(db.stops)){
        clearInterval(timer);
        if(qrHandled)return;qrHandled=true;
        try{sessionStorage.setItem('rvtecQrPresenceMachines',JSON.stringify([...(JSON.parse(sessionStorage.getItem('rvtecQrPresenceMachines')||'[]')),String(m.id)]));sessionStorage.setItem('rvtecQrPresenceAt:'+String(m.id),new Date().toISOString());}catch(e){}
        if(typeof window.canEditData==='function'&&!window.canEditData()){alert('Faça login com um perfil autorizado para abrir ou consultar OS da máquina 122.');return;}
        openModal(m);
      }else if(tries>=60){clearInterval(timer);alert('Não foi possível identificar a máquina 122. Verifique o cadastro e a conexão do RVTEC.');}
    },250);
  }
  waitForMachine();
})();
</script>
"""

def main():
    if len(sys.argv)!=2: raise SystemExit("Uso: patch_machine122_qr_open_os.py <index.html>")
    p=Path(sys.argv[1]); html=p.read_text(encoding="utf-8")
    marker='id="rvtec-machine122-qr-open-os"'
    if marker in html:
        print("OK: abertura de OS pelo QR já aplicada."); return
    pos=html.rfind("</body>")
    if pos<0: raise SystemExit("ERRO: </body> não encontrado")
    html=html[:pos]+PATCH+"\n"+html[pos:]
    p.write_text(html,encoding="utf-8")
    print("OK: QR máquina 122 abre escolha Nova OS/Consultar OS e cria OS vinculada.")
if __name__=="__main__": main()
