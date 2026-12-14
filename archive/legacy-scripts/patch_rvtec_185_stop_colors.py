from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

css = """
/* RVTEC 1.8.5 — identificação visual das paradas */
.rvtec-stop-card{border:2px solid transparent;border-radius:12px;padding:12px;margin:10px 0;transition:background .2s,border-color .2s}
.rvtec-stop-card .rvtec-stop-state{display:inline-flex;align-items:center;padding:5px 9px;border-radius:7px;font-size:10px;font-weight:900;letter-spacing:.04em;margin:0 0 8px}
.rvtec-stop-card.rvtec-stop-red{background:#fff0f0;border-color:#c62828}
.rvtec-stop-card.rvtec-stop-red .rvtec-stop-state{background:#c62828;color:#fff;animation:rvtecStopBlink 1s steps(2,start) infinite}
.rvtec-stop-card.rvtec-stop-yellow{background:#fff8df;border-color:#d9a000}
.rvtec-stop-card.rvtec-stop-yellow .rvtec-stop-state{background:#d9a000;color:#302400}
.rvtec-stop-card.rvtec-stop-green{background:#eaf7ef;border-color:#16834b}
.rvtec-stop-card.rvtec-stop-green .rvtec-stop-state{background:#16834b;color:#fff}
@keyframes rvtecStopBlink{50%{opacity:.45}}
"""
if "RVTEC 1.8.5 — identificação visual das paradas" not in s:
    s = s.replace("</style>", css + "\n</style>", 1)

helper = """
function rvtecStopVisualState(stop){
 if(stop.end)return {key:'green',label:'PARADA FINALIZADA'};
 if(typeof rvtecHasStartedOrderForStop==='function' && rvtecHasStartedOrderForStop(stop))return {key:'yellow',label:'EM ATENDIMENTO'};
 return {key:'red',label:'AGUARDANDO ATENDIMENTO'};
}
"""
if "function rvtecStopVisualState(stop)" not in s:
    if "function render(){" not in s:
        raise SystemExit("Função render() não encontrada.")
    s = s.replace("function render(){", helper + "\nfunction render(){", 1)

old = """$('stopList').innerHTML=db.stops.length?db.stops.map(s=>{let a=toLocalInput(s.start),b=s.end?toLocalInput(s.end):'';return `<div class="item"><div style="flex:1;min-width:0"><h3>${esc(mname(s.machine))} — ${esc(s.cause)}"""
new = """$('stopList').innerHTML=db.stops.length?db.stops.map(s=>{let a=toLocalInput(s.start),b=s.end?toLocalInput(s.end):'',visual=rvtecStopVisualState(s);return `<div class="item rvtec-stop-card rvtec-stop-${visual.key}"><div style="flex:1;min-width:0"><span class="rvtec-stop-state">${visual.label}</span><h3>${esc(mname(s.machine))} — ${esc(s.cause)}"""
if old not in s:
    raise SystemExit("Estrutura da lista de paradas não corresponde à fonte 1.8.5; sem alteração.")
s = s.replace(old, new, 1)

if "rvtec-openrouter.reginaldovsantos.workers.dev" not in s:
    raise SystemExit("Worker OpenRouter ausente; abortando.")
p.write_text(s, encoding="utf-8")
print("OK: estados coloridos aplicados; integração OpenRouter preservada.")
