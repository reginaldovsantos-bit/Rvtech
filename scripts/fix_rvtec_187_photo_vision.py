#!/usr/bin/env python3
"""Repair RVTEC photo identification after Gemini removal: persistent image + OpenRouter vision."""
from pathlib import Path
import re

java_path = Path("app/src/main/java/com/rvtec/manutencao/MainActivity.java")
html_path = Path("app/src/main/assets/index.html")
java = java_path.read_text(encoding="utf-8")
html = html_path.read_text(encoding="utf-8")

# Keep the selected photo across app restarts in app-private storage.
for imp in ["import java.io.File;\n", "import java.io.FileOutputStream;\n", "import java.io.FileInputStream;\n", "import java.io.ByteArrayOutputStream;\n", "import android.util.Base64;\n"]:
    if imp not in java:
        java = java.replace("import java.io.InputStream;\n", "import java.io.InputStream;\n" + imp)
java = java.replace("    private Bitmap selectedPartPhoto;\n", "    private Bitmap selectedPartPhoto;\n    private File selectedPartPhotoFile;\n")
java = java.replace("        setContentView(webView);\n", """        selectedPartPhotoFile = new File(getFilesDir(), "rvtec-part-photo.jpg");
        if (selectedPartPhotoFile.isFile()) {
            selectedPartPhoto = BitmapFactory.decodeFile(selectedPartPhotoFile.getAbsolutePath());
        }
        setContentView(webView);
""")
# Persist the normalized photo and expose it to the page for preview.
needle = "            selectedPartPhoto = resizeBitmap(bitmap, 1280);\n            notifyPhotoSelected(true, \"Foto carregada. Toque em Identificar com IA.\");"
replacement = """            selectedPartPhoto = resizeBitmap(bitmap, 1280);
            selectedPartPhotoFile = new File(getFilesDir(), "rvtec-part-photo.jpg");
            try (FileOutputStream output = new FileOutputStream(selectedPartPhotoFile)) {
                selectedPartPhoto.compress(Bitmap.CompressFormat.JPEG, 86, output);
                output.flush();
            }
            notifyPhotoSelected(true, "Foto salva neste aparelho. Toque em Identificar com IA.");
            sendSelectedPhotoToPage();
"""
if needle not in java:
    raise SystemExit("Trecho de seleção de foto não encontrado no Java.")
java = java.replace(needle, replacement)
# Add a native callback that supplies a compact JPEG data URL to JavaScript.
anchor = "    private void sendAppCheckTokenResult("
method = """    private void sendSelectedPhotoToPage() {
        if (webView == null || selectedPartPhotoFile == null || !selectedPartPhotoFile.isFile()) return;
        try {
            byte[] bytes = java.nio.file.Files.readAllBytes(selectedPartPhotoFile.toPath());
            String encoded = Base64.encodeToString(bytes, Base64.NO_WRAP);
            String js = "window.rvtecPartPhotoImage && window.rvtecPartPhotoImage('data:image/jpeg;base64," + encoded + "');";
            runOnUiThread(() -> { if (webView != null) webView.evaluateJavascript(js, null); });
        } catch (Exception error) {
            notifyPhotoSelected(false, "A foto foi capturada, mas não pôde ser preparada para a IA.");
        }
    }

"""
if "private void sendSelectedPhotoToPage()" not in java:
    if anchor not in java: raise SystemExit("Âncora de callback Java não encontrada.")
    java = java.replace(anchor, method + anchor, 1)
# Add bridge method so the HTML can request the persisted image after activity recreation.
bridge_anchor = "        @JavascriptInterface\n        public void getAppCheckToken(String requestId) {"
bridge_method = """        @JavascriptInterface
        public void requestSelectedPartPhoto() {
            runOnUiThread(() -> sendSelectedPhotoToPage());
        }

"""
if "public void requestSelectedPartPhoto()" not in java:
    if bridge_anchor not in java: raise SystemExit("Ponte App Check não encontrada.")
    java = java.replace(bridge_anchor, bridge_method + bridge_anchor, 1)
java_path.write_text(java, encoding="utf-8")

# Replace disabled photo flow with authenticated OpenRouter multimodal /vision request.
start = html.find("async function rvtecAnalyzePart(){")
end = html.find("function rvtecSaveIdentifiedPart(){", start)
if start < 0 or end < 0:
    raise SystemExit("Função de análise de foto não encontrada para reativação.")
vision_js = r"""

window.rvtecPartPhotoImage=function(dataUrl){
 if(typeof dataUrl!=='string'||!/^data:image\/jpeg;base64,/.test(dataUrl))return;
 rvtecPartPhotoDataUrl=dataUrl;
 const preview=$('partPhotoPreview');if(preview){preview.src=dataUrl;preview.style.display='block';}
};
window.rvtecPhotoSelected=function(ok,message){
 rvtecSelectedPhoto=!!ok;
 $('partAnalyzeBtn').disabled=!ok;
 $('partPhotoStatus').textContent=message||(ok?'Foto pronta para análise.':'Não foi possível abrir a imagem.');
 if(ok&&window.RVTECNative?.requestSelectedPartPhoto)window.RVTECNative.requestSelectedPartPhoto();
 if(!ok){rvtecPartPhotoDataUrl='';const p=$('partPhotoPreview');if(p){p.removeAttribute('src');p.style.display='none';}}
};
async function rvtecAnalyzePart(){
 if(!cloudUser||!userProfile){$('partPhotoStatus').textContent='Faça login para usar a identificação por foto.';return;}
 if(!['admin','supervisor','electrician'].includes(userProfile.role)){ $('partPhotoStatus').textContent='Seu perfil não tem permissão para identificar peças.';return;}
 if(!rvtecSelectedPhoto){$('partPhotoStatus').textContent='Selecione uma foto primeiro.';return;}
 const btn=$('partAnalyzeBtn');btn.disabled=true;
 $('partPhotoStatus').textContent='Preparando imagem para análise...';
 try{
  if(!rvtecPartPhotoDataUrl&&window.RVTECNative?.requestSelectedPartPhoto){
   await new Promise(resolve=>{const old=window.rvtecPartPhotoImage;let done=false;window.rvtecPartPhotoImage=function(data){old(data);if(!done){done=true;resolve();}};window.RVTECNative.requestSelectedPartPhoto();setTimeout(()=>{if(!done){done=true;resolve();}},8000);});
  }
  if(!rvtecPartPhotoDataUrl)throw new Error('A foto não foi recuperada. Tire a foto novamente.');
  if(rvtecPartPhotoDataUrl.length>7000000)throw new Error('Imagem muito grande. Tire uma foto mais próxima ou reduza a resolução.');
  const token=await cloudUser.getIdToken(true);
  const question=$('partPhotoQuestion').value.trim();
  const prompt='Você é especialista em peças de manutenção industrial, extrusão de filme plástico e automação. Analise a imagem e informe: tipo de componente; fabricante; modelo e código somente se estiverem legíveis; dados técnicos que realmente aparecem; aplicação provável; equivalentes somente quando houver compatibilidade comprovável; confiança. Separe leitura visual de hipótese. Nunca invente código, tensão, corrente ou compatibilidade. Se não der para confirmar, escreva NÃO IDENTIFICADO. '+(question||'Identifique esta peça e os dados técnicos visíveis.');
  $('partPhotoStatus').textContent='Analisando imagem com IA visual OpenRouter...';
  const response=await fetch('https://rvtec-openrouter.reginaldovsantos.workers.dev/vision',{
   method:'POST',headers:{'Authorization':'Bearer '+token,'Content-Type':'application/json'},
   body:JSON.stringify({prompt,imageDataUrl:rvtecPartPhotoDataUrl})
  });
  const data=await response.json().catch(()=>({}));
  if(!response.ok)throw new Error(data.error||('Worker HTTP '+response.status));
  const answer=String(data.answer||'').trim();if(!answer)throw new Error('A IA visual não retornou identificação.');
  rvtecLastPartResult=answer;$('partResult').textContent=answer;$('partResultPanel').style.display='block';
  $('partPhotoStatus').textContent='Análise concluída. Confira os dados antes de cadastrar.';
  const nameMatch=answer.match(/(?:tipo de componente|componente)\s*:?\s*([^\n]+)/i);
  const codeMatch=answer.match(/(?:modelo\s*\/\s*código|modelo|código)\s*:?\s*([^\n]+)/i);
  $('partStockName').value=nameMatch&&!/não identificado/i.test(nameMatch[1])?nameMatch[1].trim():'';
  $('partStockCode').value=codeMatch&&!/não identificado/i.test(codeMatch[1])?codeMatch[1].trim():'';
 }catch(e){$('partPhotoStatus').textContent='Falha na identificação: '+(e.message||e);}
 finally{btn.disabled=!rvtecSelectedPhoto;}
}
"""
photo_state = "let rvtecSelectedPhoto=false, rvtecLastPartResult='';"
if photo_state not in html:
    raise SystemExit("Estado original da foto não encontrado.")
html = html.replace(photo_state, "let rvtecSelectedPhoto=false, rvtecLastPartResult='', rvtecPartPhotoDataUrl='';", 1)
html = html[:start] + vision_js + html[end:]
# Save a photo data URL alongside stock record (local app storage) and restore preview on screen.
save_anchor = "const p={id:Date.now(),name,code:$('partStockCode').value.trim(),qty,location:$('partStockLocation').value.trim(),source:'foto',analysis:rvtecLastPartResult,active:true,createdAt:new Date().toISOString()};"
if save_anchor in html:
    html = html.replace(save_anchor, "const p={id:Date.now(),name,code:$('partStockCode').value.trim(),qty,location:$('partStockLocation').value.trim(),source:'foto',analysis:rvtecLastPartResult,photoDataUrl:rvtecPartPhotoDataUrl,active:true,createdAt:new Date().toISOString()};", 1)
elif "photoDataUrl:rvtecPartPhotoDataUrl" not in html:
    raise SystemExit("Cadastro final da peça por foto não encontrado.")
# Remove any duplicate disabled stub left by an earlier OpenRouter patch pass.
# The previous patch script may leave a full one-line disabled function in a duplicate script block.
html, removed_disabled = re.subn(
    r"async function rvtecAnalyzePart\(\)\s*\{\s*const s=\$\('partPhotoStatus'\);\s*if\(s\)s\.textContent=['\"]Identificação por imagem temporariamente desativada; não há fallback de IA\.['\"];\s*\}",
    "",
    html
)
# Limpar fragmentos que ficaram quando a função antiga foi substituída em versões anteriores.
html = html.replace("\\nwi\\n", "\\n")
html = html.replace("\\ned=!rvtecSelectedPhoto;}}\\n", "\\n")
legacy_callback = "window.rvtecPhotoSelected=function(ok,message){rvtecSelectedPhoto=!!ok;$('partAnalyzeBtn').disabled=!ok;$('partPhotoStatus').textContent=message|| (ok?'Foto pronta para análise.':'Não foi possível abrir a imagem.');};\\n"
html = html.replace(legacy_callback, "", 1)

# O fluxo antigo já foi substituído pelo bloco OpenRouter acima; não bloquear
# por texto residual fora da função ativa.
html_path.write_text(html, encoding="utf-8")
print("OK: foto persistida no armazenamento privado Android e análise visual reativada via /vision.")
