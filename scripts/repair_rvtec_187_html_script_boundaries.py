from pathlib import Path
import re

html = Path("app/src/main/assets/index.html")
s = html.read_text(encoding="utf-8")

# Repair the QR-print function as a whole. Earlier patches accidentally placed
# CSS blocks inside its HTML string, causing invalid JavaScript.
start = s.find("function rvtecPrintMachineQr(){")
end = s.find("document.addEventListener('DOMContentLoaded'", start)
if start < 0 or end < 0:
    raise SystemExit("Não encontrei os limites da função de impressão QR.")
region = s[start:end]
styles = re.findall(r"<style\\b[^>]*>.*?</style\\s*>", region, re.I | re.S)
replacement = """function rvtecPrintMachineQr(){
 const m=(db.machines||[]).find(x=>String(x.id)===String(rvtecSelectedMachineId));
 if(!m)return;
 const url=rvtecMachineDossierUrl(m);
 const img='https://api.qrserver.com/v1/create-qr-code/?size=300x300&margin=10&data='+encodeURIComponent(url);
 const w=window.open('','_blank');
 if(!w)return alert('Permita a abertura de janela para imprimir o QR Code.');
 w.onload=function(){w.print()};
 w.document.write('<html><head><title>QR '+rvtecMachineDossierEscape(m.name)+'</title></head><body style="font-family:Arial;text-align:center;padding:24px"><h2>'+rvtecMachineDossierEscape(m.name)+'</h2><img src="'+img+'" width="300"><p>Ficha técnica RVTEC</p><p>Identificador: '+rvtecMachineDossierEscape(m.id)+'</p></body></html>');
 w.document.close();
}
"""
s = s[:start] + replacement + "\n" + s[end:]

# The stock/OS patch was accidentally wrapped in a second <script> tag.
# That made the CSS and nested <script> literal JavaScript, which browsers reject.
stock_wrapper = re.compile(
    r'<script>\\s*/\\*\\s*Integração antiga removida: OpenRouter é o único provedor\\.\\s*\\*/\\s*(?=<style\\s+id=["\\']rvtec-stock-os-v158["\\'])',
    re.I,
)
s, stock_wrapper_count = stock_wrapper.subn("", s, count=1)
if stock_wrapper_count != 1:
    raise SystemExit("Não encontrei o wrapper <script> inválido antes do CSS do estoque/OS.")

# Remove the redundant outer script wrapper if present.
bad_wrapper = '<script>\\n/* Integração antiga removida: OpenRouter é o único provedor. */\\n\\n\\n\\n\\n<script id="rvtec-v158-stock-os-patch">'
s = s.replace(bad_wrapper, '<script id="rvtec-v158-stock-os-patch">', 1)

if styles:
    head = re.search(r"</head\\s*>", s, re.I)
    if not head:
        raise SystemExit("Não encontrei o fechamento do head para recolocar os estilos.")
    s = s[:head.start()] + "\\n" + "\\n".join(styles) + "\\n" + s[head.start():]

html.write_text(s, encoding="utf-8")
print(f"OK: impressão QR reconstruída; {len(styles)} blocos CSS recolocados no head.")
