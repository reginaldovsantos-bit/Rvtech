# Integração OpenRouter — RVTEC

## O que esta função faz
- Mantém a chave OpenRouter no secret `OPENROUTER_API_KEY` do Cloudflare Worker.
- Valida o Firebase ID token e consulta o perfil `rvtec_users/{uid}` no Firestore.
- Libera a IA somente para perfis ativos admin, supervisor e electrician.
- Disponibiliza `GET /models` e `POST /chat`.
- Permite seleção de um modelo ou análise paralela de até três modelos.

## Publicação no Cloudflare
1. Crie um Worker chamado `rvtec-openrouter` e publique o conteúdo de `worker.js`.
2. Configure a variável `FIREBASE_PROJECT_ID=rvtech-cfd2e`.
3. Configure `ALLOWED_ORIGINS=https://reginaldovsantos-bit.github.io`.
4. Cadastre como secrets (não como texto no código): `OPENROUTER_API_KEY` e `FIREBASE_WEB_API_KEY`.
5. Confira as regras do Firestore: o usuário autenticado precisa conseguir ler o próprio documento em `rvtec_users/{uid}`.
6. Teste `GET /health`, depois entre no RVTEC e teste `GET /models` e `POST /chat`.

## Segurança
Nunca coloque a chave OpenRouter no HTML, APK, GitHub, localStorage ou mensagens. Configure limites de crédito na chave OpenRouter. O Worker valida sessão e perfil no Firestore antes de encaminhar solicitações.

## Observação
O Worker não fica publicado automaticamente ao enviar os arquivos ao GitHub. A publicação no Cloudflare e a configuração dos secrets são etapas separadas.
