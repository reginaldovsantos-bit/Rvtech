from pathlib import Path
import sys

html_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('app/src/main/assets/index.html')
html = html_path.read_text(encoding='utf-8')
marker = '<script id="rvtec-machine-dossier">'
if marker not in html:
    raise SystemExit('Bloco rvtec-machine-dossier não encontrado')
if 'rvtec-local-qrcode-generator' in html:
    print('QR local já aplicado')
    raise SystemExit(0)
lib_path = Path(__file__).parent / 'vendor' / 'qrcode.min.js'
lib = lib_path.read_text(encoding='utf-8').strip()
if not lib.startswith('var QRCode'):
    raise SystemExit('Biblioteca QRCode local inválida')
html = html.replace(marker, '<script id="rvtec-local-qrcode-generator">\n' + lib + '\n</script>\n' + marker, 1)
addon = r'''
<script id="rvtec-qr-webview-fix">
(function(){
  function selectedMachine(){var selectedId=(typeof rvtecSelectedMachineId!=='undefined'&&rvtecSelectedMachineId!==null)?rvtecSelectedMachineId:(window.rvtecSelectedMachineId??null);var machines=(typeof db!=='undefined'&&db&&Array.isArray(db.machines))?db.machines:((window.db&&Array.isArray(window.db.machines))?window.db.machines:[]);if(selectedId===null||selectedId===undefined)return null;return machines.find(function(x){return String(x.id)===String(selectedId);})||null;}
  function renderLocalQr(target,url,size){
    if(typeof QRCode!=='function')throw new Error('Gerador local de QR Code não carregado');
    target.innerHTML='';
    new QRCode(target,{text:url,width:size,height:size,colorDark:'#10283f',colorLight:'#ffffff',correctLevel:QRCode.CorrectLevel.M});
  }
  window.rvtecRenderMachineDossier=function(){
    var m=selectedMachine();if(!m)return;
    var d=m.technicalDossier||{};var qr=document.getElementById('rvtecMachineQrPreview');if(!qr)return;
    qr.dataset.machineId=String(m.id);
    var url=window.rvtecMachineDossierUrl(m);
    qr.innerHTML='<div style="display:flex;gap:14px;align-items:center;flex-wrap:wrap"><div id="rvtecMachineQrLocal" style="width:148px;height:148px;padding:8px;background:#fff;border:1px solid #d7e0e8;border-radius:10px;display:flex;align-items:center;justify-content:center"></div><div style="min-width:180px;flex:1"><b>QR Code — '+rvtecMachineDossierEscape(m.name)+'</b><div class="muted">Leia com a câmera para abrir esta máquina no RVTEC.</div><small class="muted">Identificador: '+rvtecMachineDossierEscape(m.id)+'</small><div><a href="'+rvtecMachineDossierEscape(url)+'" target="_blank" rel="noopener">Abrir endereço do QR</a></div></div></div>';
    renderLocalQr(document.getElementById('rvtecMachineQrLocal'),url,132);
    var summary=document.getElementById('rvtecMachineDossierSummary');if(summary){
      var rows=[['Diagramas elétricos / comando / potência',d.electrical],['Esquemas hidráulicos / pneumáticos',d.fluid],['Inversores e parâmetros',d.drives],['Gravimétrico',d.gravimetric],['Células de carga',d.loadCells],['Calibração da balança',d.scale],['Erros e soluções',d.faults]];
      summary.innerHTML=rows.map(function(r){return '<div class="item"><div><b>'+r[0]+'</b><div class="muted">'+(r[1]?rvtecMachineDossierEscape(r[1]).replace(/\n/g,'<br>'):'Não cadastrado')+'</div></div></div>';}).join('')+'<small class="muted">Última atualização: '+(d.updatedAt?new Date(d.updatedAt).toLocaleString('pt-BR'):'Ainda não atualizada')+' • '+rvtecMachineDossierEscape(d.updatedBy||'')+'</small>';
    }
  };
  window.rvtecPrintMachineQr=function(){
    var m=selectedMachine();
    if(!m){alert('Abra a ficha de uma máquina antes de gerar o QR Code.');return;}
    var url=window.rvtecMachineDossierUrl(m);
    if(!url){alert('Não foi possível montar o endereço desta máquina.');return;}
    var old=document.getElementById('rvtecQrPrintModal');if(old)old.remove();
    var modal=document.createElement('div');modal.id='rvtecQrPrintModal';
    modal.style.cssText='position:fixed;inset:0;z-index:2147483000;background:rgba(8,24,40,.78);display:flex;align-items:center;justify-content:center;padding:16px;box-sizing:border-box';
    modal.innerHTML='<div style="background:#fff;color:#10283f;border-radius:16px;padding:20px;max-width:420px;width:100%;max-height:90vh;overflow:auto;text-align:center;box-shadow:0 12px 40px rgba(0,0,0,.3)"><h2 style="margin:0 0 8px">QR Code — '+rvtecMachineDossierEscape(m.name)+'</h2><p style="margin:0 0 12px">Máquina: '+rvtecMachineDossierEscape(m.id)+'</p><div id="rvtecQrPrintCanvas" style="display:flex;justify-content:center;align-items:center;min-height:300px;background:#fff;margin:8px auto"></div><p style="font-size:12px;word-break:break-all;color:#526477">'+rvtecMachineDossierEscape(url)+'</p><div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap"><button type="button" id="rvtecQrCopyUrl" style="padding:12px 16px">Copiar endereço</button><button type="button" id="rvtecQrPrintNow" style="padding:12px 16px">Imprimir</button><button type="button" id="rvtecQrClose" style="padding:12px 16px">Fechar</button></div></div>';
    document.body.appendChild(modal);
    try{renderLocalQr(document.getElementById('rvtecQrPrintCanvas'),url,280);}
    catch(err){modal.remove();alert('Falha ao gerar QR Code: '+String(err&&err.message||err));return;}
    document.getElementById('rvtecQrClose').onclick=function(){modal.remove();};
    document.getElementById('rvtecQrCopyUrl').onclick=function(){if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(url).then(function(){alert('Endereço copiado.');}).catch(function(){prompt('Copie o endereço:',url);});}else prompt('Copie o endereço:',url);};
    document.getElementById('rvtecQrPrintNow').onclick=function(){try{window.print();}catch(e){alert('O QR está exibido na tela. Use a captura de tela ou a opção de impressão do Android.');}};
  };
  // O detalhe da máquina é recriado por render(); observe a área do QR e gere
  // novamente quando ela entrar no DOM ou quando a máquina selecionada mudar.
  function refreshQrPreview(){
    var target=document.getElementById('rvtecMachineQrPreview');
    if(!target)return;
    var m=selectedMachine();
    if(!m)return;
    if(target.dataset.machineId!==String(m.id)||!document.getElementById('rvtecMachineQrLocal')){
      try{window.rvtecRenderMachineDossier();}
      catch(err){target.innerHTML='<div style="color:#b42318;padding:8px">Não foi possível gerar o QR Code: '+String(err&&err.message||err)+'</div>';}
    }
  }
  var observer=new MutationObserver(function(){refreshQrPreview();});
  observer.observe(document.documentElement,{childList:true,subtree:true});
  document.addEventListener('DOMContentLoaded',refreshQrPreview);
  // Captura o botão mesmo quando o WebView não resolve corretamente o onclick inline.
  document.addEventListener('click',function(event){
    var button=event.target&&event.target.closest?event.target.closest('button'):null;
    if(!button)return;
    var label=(button.textContent||'').trim().toLowerCase();
    if(label!=='imprimir qr code')return;
    event.preventDefault();event.stopPropagation();event.stopImmediatePropagation();
    try{window.rvtecPrintMachineQr();}
    catch(err){alert('Falha ao imprimir QR Code: '+String(err&&err.message||err));}
  },true);
  // Atualiza após a ficha técnica ser redesenhada pela navegação interna.
  var refreshCount=0;
  var refreshTimer=setInterval(function(){refreshQrPreview();if(++refreshCount>=40)clearInterval(refreshTimer);},500);
})();
</script>
'''
start = html.index(marker)
end = html.index('</script>', start) + len('</script>')
html = html[:end] + addon + html[end:]
html_path.write_text(html, encoding='utf-8')
print('QR Code local aplicado:', html_path)
