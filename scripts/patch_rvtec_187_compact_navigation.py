from pathlib import Path
import re

p=Path("app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")

# Preserva todos os módulos já existentes e apenas reorganiza a navegação.
nav_match=re.search(r'<nav id="nav"[^>]*>(.*?)</nav>',h,re.S)
if not nav_match: raise SystemExit("Menu original #nav não localizado.")
nav_inner=nav_match.group(1)
buttons=re.findall(r'<button\\b[^>]*data-tab="([^"]+)"[^>]*>.*?</button>',nav_inner,re.S)
if not buttons: raise SystemExit("Não foram encontrados os módulos existentes no menu.")
required={"inicio","ordens","apontamentos","maquinas","paradas","preventivas","relatorios","graficos","estoque","pecasFoto","responsaveis","diagnosticos","memoriaTecnica","iaRvtec","solicitacoes","configuracoes"}
missing=required-set(buttons)
if missing: raise SystemExit("Módulos esperados ausentes no menu original: "+", ".join(sorted(missing)))

def get_button(tab):
    m=re.search(r'<button\\b[^>]*data-tab="'+re.escape(tab)+r'"[^>]*>.*?</button>',nav_inner,re.S)
    if not m: raise SystemExit("Botão não localizado: "+tab)
    return m.group(0)
core=[get_button(x) for x in ("inicio","ordens","apontamentos","maquinas")]
# Atualiza apenas o rótulo visível de Apontamentos para Manutenção.
core[2]=re.sub(r'data-label="[^"]*"', 'data-label="Manutenção"', core[2], count=1)
core[2]=re.sub(r'>(.*?)</button>', lambda m: '>'+re.sub(r'Apontamentos|Apontamento','Manutenção',m.group(1))+'</button>', core[2], count=1, flags=re.S)
others=[get_button(x) for x in ("paradas","preventivas","relatorios","graficos","estoque","pecasFoto","responsaveis","diagnosticos","memoriaTecnica","iaRvtec","solicitacoes","configuracoes")]
new_nav='<nav id="nav" aria-label="Mais módulos">\\n'+'\\n'.join(core)+'\\n<div class="rvtec-nav-group-label">MAIS MÓDULOS</div>\\n'+'\\n'.join(others)+'\\n</nav>'
h=h[:nav_match.start()]+new_nav+h[nav_match.end():]

quick='''<div id="rvtecQuickNav" aria-label="Navegação principal">
<button class="quick-active" data-quick-tab="inicio" onclick="tab('inicio')">⌂<span>Início</span></button>
<button data-quick-tab="ordens" onclick="tab('ordens')">🧾<span>Ordens</span></button>
<button data-quick-tab="apontamentos" onclick="tab('apontamentos')">🔧<span>Manutenção</span></button>
<button data-quick-tab="maquinas" onclick="tab('maquinas')">⚙<span>Máquinas</span></button>
<button type="button" onclick="rvtecMenuToggle()" aria-label="Abrir mais módulos">☰<span>Mais módulos</span></button>
</div>
<div id="navShade" onclick="rvtecMenuToggle(false)"></div>'''
if 'id="rvtecQuickNav"' in h:
    h=re.sub(r'<div id="rvtecQuickNav".*?</div>\\s*<div id="navShade".*?</div>',quick,h,count=1,flags=re.S)
else:
    pos=h.index('<nav id="nav"')
    h=h[:pos]+quick+'\\n'+h[pos:]

css='''<style id="rvtec-187-compact-navigation">
#rvtecQuickNav{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;padding:10px 12px;background:var(--card);border-bottom:1px solid var(--line)}
#rvtecQuickNav button{min-width:0;min-height:66px;border:1px solid var(--line);border-radius:11px;background:#f1f5f8;color:#172635;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;font-size:21px;font-weight:800;padding:7px 3px}
#rvtecQuickNav button span{font-size:10px;line-height:1.1;white-space:normal;text-align:center}
#rvtecQuickNav button.quick-active{background:#2467a5;color:#fff;border-color:#2467a5}
#nav.rvtec-compact-menu{display:flex;flex-direction:column;position:fixed;z-index:20;left:0;top:0;bottom:0;width:min(82vw,300px);padding:72px 12px 18px;overflow-y:auto;transform:translateX(-105%);transition:transform .22s ease;box-shadow:12px 0 35px #10283f35;border:0;background:var(--card)}
#nav.rvtec-compact-menu.open{transform:translateX(0)}
#nav.rvtec-compact-menu button{display:block;text-align:left;padding:13px 14px;font-size:14px}
#nav .rvtec-nav-group-label{padding:10px 5px 3px;color:var(--muted);font-size:10px;font-weight:850;letter-spacing:.12em}
#navShade{display:none;position:fixed;inset:0;background:#08182788;z-index:19}
#navShade.show{display:block}
body.rvtec-menu-open{overflow:hidden!important}
@media(max-width:380px){#rvtecQuickNav button span{font-size:9px}}
</style>'''
if 'rvtec-187-compact-navigation' not in h:
    h=h.replace('</head>',css+'\\n</head>',1)

js='''<script id="rvtec-187-compact-navigation-js">
(function(){
 const nav=document.getElementById('nav'),shade=document.getElementById('navShade');
 if(!nav||!shade)return;
 nav.classList.add('rvtec-compact-menu');
 window.rvtecMenuToggle=function(force){
  const open=force===true||(force!==false&&!nav.classList.contains('open'));
  nav.classList.toggle('open',open);shade.classList.toggle('show',open);
  document.body.classList.toggle('rvtec-menu-open',open);
 };
 nav.addEventListener('click',function(e){if(e.target.closest('button[data-tab]'))window.rvtecMenuToggle(false);});
 const originalTab=window.tab;
 if(typeof originalTab==='function'&&!window.rvtecCompactTabWrapped){
  window.tab=function(id){
   const result=originalTab.apply(this,arguments);
   document.querySelectorAll('#rvtecQuickNav [data-quick-tab]').forEach(b=>b.classList.toggle('quick-active',b.dataset.quickTab===String(id)));
   window.rvtecMenuToggle(false);
   return result;
  };
  window.rvtecCompactTabWrapped=true;
 }
})();
</script>'''
if 'rvtec-187-compact-navigation-js' not in h:
    h=h.replace('</body>',js+'\\n</body>',1)
for token in ['data-quick-tab="apontamentos"','data-label="Manutenção"','rvtec-nav-group-label','rvtecMenuToggle','id="rvtec-187-compact-navigation"']:
    if token not in h: raise SystemExit("Validação da navegação falhou: "+token)
p.write_text(h,encoding="utf-8")
print("OK: navegação principal compacta; Manutenção aponta para Apontamentos; demais módulos preservados.")
