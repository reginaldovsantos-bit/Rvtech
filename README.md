# RVTEC — repositório de compilação

## Fonte Android ativa
O projeto Android usado pelo fluxo oficial é:
`RVTEC-1.8.7-FONTE-TAREFAS-1-E-2-LIMPA.zip`

Não substitua esse arquivo por outra versão sem validar a fonte e o APK.

## Gerar o APK
1. Abra **Actions** no GitHub.
2. Selecione **RVTEC 1.8.7 - Build principal automático**.
3. Use **Run workflow** para iniciar manualmente.
4. Após sucesso, baixe o artefato **RVTEC-1.8.7-APK**.

A alteração do ZIP de fonte principal também aciona o build automaticamente. Para forçar uma compilação sem trocar a fonte, atualize o contador em `scripts/build-rvtec-187.trigger`. Alterações em workflows, documentação e arquivos de arquivo não disparam a compilação.

## Organização
- `.github/workflows/`: somente o workflow oficial de APK.
- `archive/workflows/`: workflows antigos preservados, fora da pasta executável do GitHub Actions.
- `archive/legacy-sources/`: fontes ZIP/HTML antigas preservadas.
- `archive/legacy-patches/`: patches e artefatos técnicos antigos preservados.
- `openrouter-worker/`, `docs/` e `scripts/`: mantidos no local original.
