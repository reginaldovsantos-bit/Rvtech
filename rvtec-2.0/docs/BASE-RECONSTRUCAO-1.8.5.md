# Base de reconstrução RVTEC 2.0

## Branch de trabalho
`rebuild/rvtec-1.8.5-source-base`

## Origem confirmada no repositório
- `index.html`: fonte da interface legada RVTEC 1.8.5, com estrutura, estilos, navegação e telas.
- `RVTEC_1.8.5_SEM_BOTAO_MENU.zip`: pacote-fonte legado preservado no repositório.
- `rvtec-2.0/`: projeto Android nativo Kotlin/Jetpack Compose existente, separado da aplicação legada.

## Diretriz
Usar a interface e os fluxos da 1.8.5 como referência funcional e visual, reconstruindo as telas no projeto Android nativo em `rvtec-2.0/`. Não incorporar a interface HTML por WebView e não sobrescrever a versão legada.

## Segurança
A branch `integration/rvtec-2.0-alpha05-ui-centralized` e a branch principal permanecem intactas. Esta branch é isolada para reconstrução e validação.

## Próxima sequência técnica
1. Mapear telas, campos, ações e regras do `index.html`.
2. Comparar cada fluxo com os modelos e repositórios Kotlin existentes.
3. Reconstruir primeiro cabeçalho, navegação e painel inicial com dimensões equivalentes à referência.
4. Migrar os módulos progressivamente, preservando dados e integrações já existentes.
5. Executar build e testes antes de disponibilizar APK.
