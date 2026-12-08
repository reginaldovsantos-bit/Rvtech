from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
# Painel "Máquinas paradas agora": vermelho mais claro e texto branco legível,
# sem piscar continuamente. A identificação só troca se houver mais de uma parada.
css = """
<style id="rvtec-stopped-card-readable">
#rvtecStoppedMachinesCard.rvtec-order-alert{
  background:#ef5350!important;
  border:2px solid #c62828!important;
  color:#fff!important;
  animation:none!important;
  box-shadow:0 2px 8px rgba(120,20,20,.22)!important;
}
#rvtecStoppedMachinesCard.rvtec-order-alert>span,
#rvtecStoppedMachinesCard.rvtec-order-alert>strong,
#rvtecStoppedMachinesCard.rvtec-order-alert .rvtec-stopped-machine-name{
  color:#fff!important;
  text-shadow:0 1px 2px rgba(80,0,0,.45)!important;
  font-weight:900!important;
}
#rvtecStoppedMachinesCard.rvtec-order-alert .rvtec-stopped-machine-name{
  display:block!important;
  font-size:17px!important;
  line-height:1.35!important;
  border-top:1px solid rgba(255,255,255,.65)!important;
}
#rvtecStoppedMachinesCard.rvtec-order-alert strong{
  animation:none!important;
}
</style>
"""
if 'id="rvtec-stopped-card-readable"' not in s:
    pos=s.rfind('</body>')
    if pos<0: raise SystemExit('Fechamento final de body ausente')
    s=s[:pos]+css+'\n'+s[pos:]
import re
old_match=re.search(r'setInterval[(]rvtecRotateDashboardOrderAlert,[0-9]+[)]',s)
old=old_match.group(0) if old_match else None
if old:
    s=s.replace(old,'setInterval(rvtecRotateDashboardOrderAlert,60000)',1)
elif 'setInterval(rvtecRotateDashboardOrderAlert,60000)' not in s:
    raise SystemExit('Temporizador de alternância do cartão de máquinas paradas não encontrado')
p.write_text(s,encoding='utf-8')
print('OK: cartão vermelho mais claro, texto branco legível e alternância a cada 60 segundos.')
