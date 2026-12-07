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
    var m=selectedMachine();if(!m)return alert('Selecione uma máquina.');
    var url=window.rvtecMachineDossierUrl(m);var area=document.getElementById('rvtecQrPrintArea');
    if(!area){area=document.createElement('section');area.id='rvtecQrPrintArea';area.style.cssText='display:none;text-align:center;background:#fff;color:#10283f;padding:24px';document.body.appendChild(area);}
    area.innerHTML='<h2>'+rvtecMachineDossierEscape(m.name)+'</h2><div id="rvtecQrPrintCanvas" style="display:flex;justify-content:center;margin:20px"></div><p>Leia para abrir a máquina no RVTEC</p><p>'+rvtecMachineDossierEscape(url)+'</p>';
    renderLocalQr(document.getElementById('rvtecQrPrintCanvas'),url,300);
    var style=document.getElementById('rvtecQrPrintStyle');if(!style){style=document.createElement('style');style.id='rvtecQrPrintStyle';style.textContent='@media print{body>*:not(#rvtecQrPrintArea){display:none!important}#rvtecQrPrintArea{display:block!important;position:static!important;width:100%!important}#rvtecQrPrintArea img,#rvtecQrPrintArea canvas{display:block!important;margin:auto!important}}';document.head.appendChild(style);}
    area.style.display='block';
    try{window.print();}catch(e){alert('QR Code gerado. Use o menu do navegador para imprimir ou salvar como PDF.');}
    setTimeout(function(){area.style.display='none';},1200);
  };
})();
</script>
'''
start = html.index(marker)
end = html.index('</script>', start) + len('</script>')
html = html[:end] + addon + html[end:]
html_path.write_text(html, encoding='utf-8')
print('QR Code local aplicado:', html_path)
