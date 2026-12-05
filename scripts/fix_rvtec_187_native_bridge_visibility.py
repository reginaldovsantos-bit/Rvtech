from pathlib import Path
p=Path("app/src/main/java/com/rvtec/manutencao/MainActivity.java")
s=p.read_text(encoding="utf-8")
old="    private class NativeBridge {"
new="    public class NativeBridge {"
if old not in s:
    raise SystemExit("Classe NativeBridge privada não encontrada; não alterei o arquivo.")
s=s.replace(old,new,1)
if "webView.addJavascriptInterface(new NativeBridge(), \"RVTECNative\");" not in s:
    raise SystemExit("Registro RVTECNative não encontrado.")
if "@JavascriptInterface\n        public void getAppCheckToken(String requestId)" not in s:
    raise SystemExit("Método getAppCheckToken não encontrado.")
p.write_text(s,encoding="utf-8")
print("OK: NativeBridge agora é public; método App Check continua anotado e registrado.")
