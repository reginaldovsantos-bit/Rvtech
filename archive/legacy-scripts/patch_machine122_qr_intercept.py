from pathlib import Path
import sys
p=Path(sys.argv[1]); h=p.read_text(encoding="utf-8")
marker='id="rvtec-machine122-qr-open-os-intercept"'
if marker in h:
 print("OK: interceptação do fluxo antigo já aplicada.")
 raise SystemExit(0)
block=r"""
<script id="rvtec-machine122-qr-open-os-intercept">
(function(){
 const id=new URLSearchParams(location.search).get('rvtecMachine');
 if(!id)return;
 const original=window.rvtecOpenMachineApontamento;
 window.rvtecOpenMachineApontamento=function(machineId){
   if(String(machineId)===String(id))return;
   if(typeof original==='function')return original.apply(this,arguments);
 };
})();
</script>
"""
pos=h.rfind("</body>")
if pos<0: raise SystemExit("ERRO: </body> não encontrado")
h=h[:pos]+block+"\n"+h[pos:]
p.write_text(h,encoding="utf-8")
print("OK: QR não cria OS automaticamente antes do formulário.")
