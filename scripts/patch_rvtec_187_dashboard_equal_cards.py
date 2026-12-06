from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
css = """
<style id="rvtec-dashboard-equal-card-size">
/* Painel geral: todos os cartões com dimensões iguais, preservando a grade 2 colunas. */
#inicio>.grid{align-items:stretch!important;grid-auto-rows:190px!important}
#inicio>.grid>.stat{
  height:190px!important;
  min-height:190px!important;
  max-height:190px!important;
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
        s=s.replace('</body>',css+'\\n</body>',1)
    else:
        s+=css
p.write_text(s,encoding='utf-8')
print('OK: sete cartões do painel com 190px de altura uniforme; grade e conteúdo mantidos.')
