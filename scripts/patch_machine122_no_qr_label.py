#!/usr/bin/env python3
"""Show an unmistakable 'ATENDIMENTO SEM QR CODE' marker on pilot OS cards."""
from pathlib import Path
import sys

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Uso: patch_machine122_no_qr_label.py <index.html>")
    p = Path(sys.argv[1])
    s = p.read_text(encoding="utf-8")
    marker = 'id="rvtec-machine-122-no-qr-label"'
    if marker in s:
        print("OK: identificação sem QR já aplicada.")
        return
    old = '<h3>OS #${String(o.id).slice(-5)} — ${esc(mname(o.machine))}</h3>'
    new = old + '''
   ${o.qrAttendanceMode === 'without_qr' ? '<div id="rvtec-machine-122-no-qr-label" style="display:inline-block;margin:8px 0;padding:8px 12px;border:2px solid #b45309;background:#fff7ed;color:#9a3412;border-radius:8px;font-weight:900;letter-spacing:.3px">ATENDIMENTO SEM QR CODE</div><div class="muted">Autorizado por: '+esc(o.qrException?.supervisorName||'Supervisor')+' • Técnico: '+esc(o.qrException?.technicianName||o.technician||o.assignee||'Não informado')+' • Motivo: '+esc(o.qrException?.reason||'Não informado')+'</div>' : ''}'''
    if old not in s:
        raise SystemExit("ERRO: título do cartão de OS não encontrado; fonte não alterada.")
    s = s.replace(old, new, 1)
    oldlog = "function rvtecOrderLog(o,event,detail){"
    if oldlog not in s:
        raise SystemExit("ERRO: função de histórico não encontrada.")
    p.write_text(s, encoding="utf-8")
    print("OK: cartão de apontamento exibe marcador explícito e dados da exceção quando autorizada.")

if __name__ == "__main__":
    main()
