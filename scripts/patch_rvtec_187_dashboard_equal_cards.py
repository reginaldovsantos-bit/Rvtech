from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
css = """
<style id="rvtec-dashboard-equal-card-size">
/* Painel geral: todos os cartões com dimensões iguais, preservando a grade 2 colunas. */
#inicio>.grid{align-items:stretch!important;grid-auto-rows:160px!important}
#inicio>.grid>.stat{
  height:160px!important;
  min-height:160px!important;
  max-height:160px!important;
  box-sizing:border-box!important;
  display:flex!important;
  flex-direction:column!important;
  justify-content:flex-start!important;
  overflow:hidden!important;
}
#inicio>.grid>.stat>strong{flex:0 0 auto!important}
#inicio>.grid>.stat .rvtec-stopped-machine-name{
  max-height:48px!important;
  overflow-y:auto!important;
  line-height:1.25!important;
  overflow-wrap:anywhere!important;
}
</style>
"""
if 'id="rvtec-dashboard-equal-card-size"' not in s:
    if '</body>' in s:
        pos=s.rfind('</body>')
        if pos<0: raise SystemExit('Fechamento final de body ausente')
        s=s[:pos]+css+'\n'+s[pos:]
    else:
        s+=css
p.write_text(s,encoding='utf-8')
print('OK: sete cartões do painel com 160px de altura uniforme; grade e conteúdo mantidos.')
