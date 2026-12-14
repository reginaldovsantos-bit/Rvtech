#!/usr/bin/env python3
"""Enforce QR presence before starting Machine 122 service; keep per-OS multi-machine work."""
from pathlib import Path
import sys

JS = r"""
<script id="rvtec-machine-122-qr-attendance">
(function(){
  const KEY='rvtecQrPresenceMachines';
  function read(){try{return JSON.parse(sessionStorage.getItem(KEY)||'[]').map(String);}catch(e){return [];}}
  function write(ids){try{sessionStorage.setItem(KEY,JSON.stringify([...new Set(ids.map(String))]));}catch(e){}}
  function machineById(id){return (window.db&&Array.isArray(db.machines)?db.machines:[]).find(m=>String(m.id)===String(id));}
  function isPilot(m){
    if(!m)return false;
    const values=[m.id,m.code,m.name,m.number,m.machineNumber].map(x=>String(x||'').trim());
    return values.some(x=>x==='122'||/(^|[^0-9])122([^0-9]|$)/.test(x));
  }
  function hasPresence(id){return read().includes(String(id));}
  function recordQrOrigin(o,m){
    if(!o||!m||o.qrAttendanceMode==='without_qr'||o.qrAttendanceMode==='password')return;
    const at=sessionStorage.getItem('rvtecQrPresenceAt:'+String(m.id))||new Date().toISOString();
    o.qrAttendanceMode='qr_code';o.qrPresenceConfirmed=true;o.qrPresenceAt=at;
    o.qrOrigin={method:'QR_CODE',machineId:String(m.id),machineLabel:'122',openedAt:at};
    if(!o.qrOriginLogged){
      o.qrOriginLogged=true;
      if(typeof window.rvtecOrderLog==='function')window.rvtecOrderLog(o,'ABERTURA POR QR CODE','Máquina 122 • OS #'+String(o.id).slice(-5)+' • Técnico: '+(window.userProfile?.name||window.cloudUser?.email||'Não identificado')+' • Data/hora: '+new Date(at).toLocaleString('pt-BR'));
      if(typeof window.save==='function')window.save();
    }
  }
  function requirePresence(m){
    if(!isPilot(m)||hasPresence(m.id))return true;
    alert('Máquina 122: leia o QR Code instalado na própria máquina antes de iniciar o atendimento.');
    return false;
  }
  window.rvtecMachine122HasQrPresence=hasPresence;
  window.rvtecMachine122IsPilot=isPilot;

  // O QR abre a tela da máquina. A presença fica registrada nesta sessão do app;
  // a autenticação normal do RVTEC continua obrigatória para iniciar/editar OS.
  function activateFromUrl(){
    const id=new URLSearchParams(location.search).get('rvtecMachine');
    if(!id)return false;
    const m=machineById(id);
    if(!m)return false;
    if(isPilot(m)){
      write([...read(),String(m.id)]);
      try{sessionStorage.setItem('rvtecQrPresenceAt:'+String(m.id),new Date().toISOString());}catch(e){}
      if(!window.rvtecQrAutoOpened122){
        window.rvtecQrAutoOpened122=true;
        // Aguarda o carregamento dos dados e abre a OS/apontamento da máquina piloto.
        let tries=0;
        const openTimer=setInterval(function(){
          tries++;
          if(typeof window.rvtecOpenMachineApontamento==='function'&&window.db&&Array.isArray(db.orders)&&Array.isArray(db.stops)){
            clearInterval(openTimer);
            window.rvtecOpenMachineApontamento(m.id);
          }else if(tries>=40){clearInterval(openTimer);alert('QR lido, mas não foi possível abrir a OS. Verifique a conexão e tente novamente.');}
        },250);
      }
    }
    return true;
  }
  let attempts=0;
  const timer=setInterval(function(){attempts++;if(activateFromUrl()||attempts>=40)clearInterval(timer);},250);

  const originalAck=window.rvtecAcknowledgeOrder;
  if(typeof originalAck==='function'){
    window.rvtecAcknowledgeOrder=function(id){
      const o=(db.orders||[]).find(x=>String(x.id)===String(id));
      const m=o&&machineById(o.machine);
      if(m&&isPilot(m)&&hasPresence(m.id))recordQrOrigin(o,m);
      // O aceite pode abrir a OS; a validação de QR ou senha ocorre antes do início do serviço.
      // Sem bloqueio por quantidade de OS: um técnico pode assumir máquinas distintas.
      return originalAck.apply(this,arguments);
    };
  }

  const originalStart=window.rvtecStartFromApontamento;
  if(typeof originalStart==='function'){
    window.rvtecStartFromApontamento=function(id){
      const o=(db.orders||[]).find(x=>String(x.id)===String(id));
      const m=o&&machineById(o.machine);
      if(m&&isPilot(m)&&o.qrAttendanceMode!=='without_qr'&&o.qrAttendanceMode!=='password'&&!requirePresence(m))return;
      if(m&&isPilot(m)&&o.qrAttendanceMode!=='without_qr'&&o.qrAttendanceMode!=='password')recordQrOrigin(o,m);
      return originalStart.apply(this,arguments);
    };
  }

  const originalOpen=window.rvtecOpenMachineApontamento;
  if(typeof originalOpen==='function'){
    window.rvtecOpenMachineApontamento=function(id){
      const m=machineById(id);
      // Permite abrir a OS mesmo se o QR estiver danificado; a senha do supervisor será exigida ao iniciar.
      const result=originalOpen.apply(this,arguments);
      const selected=(db.orders||[]).find(x=>String(x.id)===String(window.rvtecSelectedApontamentoOrder));
      if(selected&&String(selected.machine)===String(m?.id))recordQrOrigin(selected,m);
      return result;
    };
  }
})();
</script>
"""

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Uso: patch_machine122_qr_attendance.py <index.html>")
    path=Path(sys.argv[1])
    html=path.read_text(encoding="utf-8")
    if 'id="rvtec-machine-122-qr-attendance"' in html:
        print("OK: regra QR máquina 122 já aplicada.")
        return
    required=[
        "function rvtecAcknowledgeOrder(id)",
        "function rvtecStartFromApontamento(id)",
        "function rvtecOpenMachineApontamento(machineId)",
        "rvtecMachineDossierUrl(machine)"
    ]
    for token in required:
        if token not in html:
            raise SystemExit("ERRO: função base não encontrada: "+token)
    pos=html.rfind("</body>")
    if pos<0: raise SystemExit("ERRO: </body> não encontrado.")
    html=html[:pos]+JS+"\n"+html[pos:]
    checks=[
        'id="rvtec-machine-122-qr-attendance"',
        "rvtecQrPresenceMachines",
        "Máquina 122: leia o QR Code",
        "Sem bloqueio por quantidade de OS"
    ]
    for token in checks:
        if token not in html: raise SystemExit("ERRO: regra QR/multi-OS incompleta: "+token)
    path.write_text(html,encoding="utf-8")
    print("OK: QR obrigatório para iniciar atendimento da máquina 122; múltiplas OS por técnico preservadas.")

if __name__=="__main__": main()
