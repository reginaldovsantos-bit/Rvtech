from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
old = """data-machine-id="'+escText(m.id)+'" aria-label="""
new = """data-machine-id="'+escText(m.id)+'" onclick="window.rvtecOpenMachineDetail(this.getAttribute('data-machine-id'))" aria-label="""
if old not in s:
    if new not in s:
        raise SystemExit("Marcação original dos cartões não encontrada; não foi feita alteração.")
else:
    s=s.replace(old,new)
# Keep a delegated listener as a fallback for dynamically recreated cards.
needle = "document.addEventListener('click',function(e){const b=e.target.closest('.rvtec-home-machine-card');if(b)window.rvtecOpenMachineDetail(b.dataset.machineId);});"
if needle not in s:
    raise SystemExit("Listener delegado esperado não encontrado.")
replacement = """document.addEventListener('click',function(e){
  const b=e.target.closest('#homeMachineStatusList .rvtec-home-machine-card');
  if(!b)return;
  if(typeof window.rvtecOpenMachineDetail==='function')window.rvtecOpenMachineDetail(b.getAttribute('data-machine-id'));
});"""
s=s.replace(needle,replacement,1)
# Ensure the generated cards are buttons and the detail modal can receive touches.
if 'id="rvtec-machine-detail-modal"' not in s or 'window.rvtecOpenMachineDetail=function' not in s:
    raise SystemExit("Ficha/modal da máquina não encontrada.")
p.write_text(s,encoding="utf-8")
print("OK: clique direto no cartão e listener delegado de segurança aplicados.")
