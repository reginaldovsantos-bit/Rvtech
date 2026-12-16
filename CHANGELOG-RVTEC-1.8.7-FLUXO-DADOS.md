# RVTEC 1.8.7 — Correção do fluxo de informações

## Base e proveniência
- Repositório: `reginaldovsantos-bit/Rvtech`
- Base: branch `fix/rvtec-187-three-status-cards-20261211`
- Commit-base: `8e642bbb865378d1371d95cc93b8426dd1a54ecb`
- Execução de origem: `49418213099`
- Artefato de origem: `RVTEC-1.8.7-PAINEL-3-CARTOES`
- SHA-256 do artefato de origem: `7ff1f5bb401ce8cb7290a9e850bca6f6ae21f6a2ec876c7c2d85531ed34ab8b2`
- SHA-256 da fonte ZIP: `00f25b2244c30df64491b360fd59ef434ac7e22c4dbfa41aacab3d2599d827bb`

## Alterações restritas ao fluxo de OS / parada / apontamento
- O botão de encerramento simplificado em Apontamentos agora adapta os campos existentes e chama a rotina avançada única `rvtecCloseFromApontamento`, sem manter um segundo caminho de gravação.
- O encerramento sincroniza OS, parada, apontamento, diagnóstico, memória técnica e baixa de estoque no registro já vinculado.
- Parada aberta sem vínculo pode ser associada à OS apenas quando existe uma única ocorrência aberta para a máquina; situações ambíguas são bloqueadas para revisão.
- O botão de liberar parada e a edição manual do fim da parada não podem liberar máquina com OS ativa.
- Abertura de OS por máquina/parada reutiliza OS ativa e evita criar uma segunda OS para a mesma máquina.
- O aceite/início do atendimento vincula a parada existente à OS e impede vínculos conflitantes.
- O histórico existente é preservado; não são apagados registros antigos nem removidos módulos.

## Testes locais executados
- `scripts/validate_rvtec.py`: verificações de pacote, versão, Firebase, IA, App Check e permissão de internet.
- `scripts/test_order_flow.js`: sintaxe dos scripts inline e cenários de encerramento, histórico, vínculo de parada, estoque, bloqueio de liberação indevida e prevenção de OS duplicada.
- A bateria também foi executada contra a fonte original; falhou no cenário em que a OS era encerrada mas a parada permanecia `Aberta`, confirmando o defeito anterior.

## Limites
A fonte local foi testada com harness JavaScript. Compilação Android e instalação/inicialização em emulador ficam a cargo do workflow desta branch. Não declarar APK validado até o workflow concluir build, verificação de assinatura e smoke test do emulador. O APK resultante é Debug; não substitui assinatura Release de produção.