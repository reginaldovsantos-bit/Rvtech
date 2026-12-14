#!/usr/bin/env python3
"""Apply only the approved square-card visual adjustment to the RVTEC 1.8.7 panel."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Uso: apply_rvtec_187_square_panel.py CAMINHO_DO_INDEX_HTML")

path = Path(sys.argv[1])
if not path.is_file():
    raise SystemExit(f"Arquivo de entrada não encontrado: {path}")

source = path.read_text(encoding="utf-8")
required = (
    '<style id="rvtec-home-neutral-cards">',
    "function rvtecRenderMachineStopAlert(){",
    'id="rvtecMachineStopBanner"',
)
missing = [marker for marker in required if marker not in source]
if missing:
    raise SystemExit("Estrutura inesperada do painel; nenhum arquivo foi alterado. Ausentes: " + ", ".join(missing))

css_id = 'id="rvtec-panel-three-square-cards"'
css = """
<style id="rvtec-panel-three-square-cards">
/* Ajuste aprovado: somente três cartões quadrados no Painel de Máquinas. */
#rvtecMachineStopBanner{display:none!important}
#painelMaquinas .rvtec-unified-state-grid{
  display:grid!important;
  grid-template-columns:repeat(3,minmax(0,1fr))!important;
  gap:9px!important;
  align-items:stretch!important;
}
#painelMaquinas .rvtec-dashboard-state-card{
  aspect-ratio:1 / 1!important;
  min-width:0!important;
  min-height:0!important;
  height:auto!important;
  padding:10px!important;
  display:flex!important;
  flex-direction:column!important;
  justify-content:flex-start!important;
  gap:7px!important;
  overflow:auto!important;
  border-radius:13px!important;
  box-sizing:border-box!important;
}
#painelMaquinas .rvtec-dashboard-card-title{
  display:block!important;
  font-size:clamp(9px,2.6vw,13px)!important;
  line-height:1.25!important;
  overflow-wrap:anywhere!important;
}
#painelMaquinas .rvtec-dashboard-state-card>strong{
  display:block!important;
  margin:0!important;
  font-size:clamp(23px,6vw,32px)!important;
  line-height:1!important;
  text-align:left!important;
}
#painelMaquinas .rvtec-panel-machine-list{
  display:flex!important;
  flex-direction:column!important;
  gap:4px!important;
  padding-top:6px!important;
  margin-top:auto!important;
  font-size:clamp(9px,2.5vw,12px)!important;
}
#painelMaquinas .rvtec-panel-machine-list button{
  font-size:inherit!important;
  line-height:1.2!important;
  overflow-wrap:anywhere!important;
  white-space:normal!important;
}
@media(max-width:360px){
  #painelMaquinas .rvtec-unified-state-grid{gap:6px!important}
  #painelMaquinas .rvtec-dashboard-state-card{padding:8px!important}
}
</style>
"""

if css_id not in source:
    if "</body>" not in source:
        raise SystemExit("Fechamento </body> não encontrado; nenhum arquivo foi alterado.")
    source = source.replace("</body>", css + "\n</body>", 1)

start = source.find("function rvtecRenderMachineStopAlert(){")
end = source.find("\n}", start)
if end < 0:
    raise SystemExit("Fim da rotina do aviso antigo não encontrado; nenhum arquivo foi alterado.")
replacement = """function rvtecRenderMachineStopAlert(){
 const navBtn=document.querySelector('nav button[data-tab="maquinas"]');
 if(navBtn)navBtn.classList.remove('rvtec-machine-stopped');
 const banner=document.getElementById('rvtecMachineStopBanner');
 if(banner){banner.classList.remove('show');banner.textContent='';banner.style.display='none';}
}"""
source = source[:start] + replacement + source[end + 2:]

if css_id not in source or "function rvtecRenderMachineStopAlert" not in source:
    raise SystemExit("Validação do painel falhou; o arquivo não será salvo.")

path.write_text(source, encoding="utf-8")
print("OK: três cartões quadrados aplicados; aviso antigo desativado; lógica de OS e estados mantida.")

# Build Android 1.8.7: inclui carregamento seguro HTTPS do WebView para autenticação Firebase.

# Rebuild após correção da dependência AndroidX WebKit.
