# LOG DE EVENTOS — RVTEC WEB

Registro persistente de pendências técnicas da conversão do site existente para experiência equivalente ao aplicativo Android.

## Escopo
- Repositório: `reginaldovsantos-bit/Rvtech`
- Linha de desenvolvimento de origem: `work/rvtec-web-audited-integration-20261216`
- Branch desta implementação: `work/rvtec-web-parity-implementation-20261216`
- Arquivo principal: `index.html`
- Referência Android: `app/src/main/assets/index.html`
- Regra: nenhuma pendência será marcada como concluída sem teste verificável.

## Eventos

### EVT-WEB-001 — Captura e identificação de peças por foto no navegador
- **Módulo afetado:** Estoque / Peças por foto / Inteligência Artificial.
- **Funcionalidade pendente:** selecionar foto pela câmera/galeria do navegador, analisar a imagem e persistir a referência da foto no cadastro da peça.
- **Problema encontrado:** a implementação atual chama `window.RVTECNative.choosePhoto` e `window.RVTECNative.identifyPhoto`; essas funções dependem da bridge Android e não existem em um navegador comum.
- **Motivo pelo qual não foi concluído:** a ponte nativa não pode ser presumida no navegador. É necessário definir e testar um fluxo web de upload/captura e integração de visão que use as credenciais/serviços já autorizados, sem expor segredos.
- **Arquivos envolvidos:** `index.html`; eventual serviço seguro de visão/upload e regras de armazenamento, se já existentes.
- **Dependências necessárias:** confirmar endpoint de visão já utilizado, política de armazenamento de imagens e permissões de acesso; não inserir chaves privadas no JavaScript público.
- **Erro encontrado:** recurso indisponível fora do WebView Android quando a bridge não está presente.
- **Solução recomendada:** validar a rota `/vision` do Worker com token Firebase e testar resposta real; implementar armazenamento remoto privado (se já suportado pela arquitetura) para sincronizar imagem entre dispositivos. A implementação atual usa IndexedDB local e mantém apenas o identificador no registro de estoque, sem enviar base64 ao documento principal. Android continua usando `RVTECNative.getSelectedPhotoDataUrl` e o callback `rvtecPhotoDataResult`.
- **Status:** PARCIALMENTE IMPLEMENTADO — captura câmera/galeria, compressão, pré-visualização, persistência local IndexedDB e exibição da miniatura no cadastro do estoque adicionadas. Exclusão da peça remove também sua imagem local. A bridge Android original de recuperação da foto foi preservada. A análise usa POST autenticado em `/vision` no Worker existente, mas o contrato/rota do Worker ainda precisa ser confirmado por teste real. A foto fica local no navegador e não sincroniza para outros dispositivos; armazenamento remoto seguro permanece pendente.

### EVT-WEB-002 — Paridade da navegação entre módulos
- **Módulo afetado:** Navegação e menus.
- **Funcionalidade pendente:** expor no navegador os módulos existentes de forma acessível e responsiva, sem perder a navegação por permissões.
- **Problema encontrado:** regras CSS acumuladas limitavam a barra principal a cinco botões, embora o HTML contenha outros módulos.
- **Motivo pelo qual não foi concluído:** corrigido nesta implementação por uma regra final de navegação horizontal; depende de validação visual e funcional em tamanhos de tela diferentes.
- **Arquivos envolvidos:** `index.html`.
- **Dependências necessárias:** validação no navegador em celular, tablet e desktop e verificação dos perfis.
- **Erro encontrado:** divergência entre os módulos definidos no HTML e os botões visíveis na navegação principal.
- **Solução recomendada:** manter todos os módulos funcionais acessíveis na navegação horizontal; respeitar o botão administrativo e as permissões existentes.
- **Status:** IMPLEMENTADO NO CÓDIGO — aguardando execução do workflow e teste visual.

### EVT-WEB-003 — Regras visuais intermitentes conflitantes
- **Módulo afetado:** Painel de máquinas / Ordens / Atendimento.
- **Funcionalidade pendente:** garantir cores estáveis sem piscar.
- **Problema encontrado:** o HTML contém declarações antigas de animação de alerta em estilos anteriores.
- **Motivo pelo qual não foi concluído:** regra final de neutralização adicionada nesta implementação; validação de regressão ainda necessária.
- **Arquivos envolvidos:** `index.html`.
- **Dependências necessárias:** executar validação estática e verificar visualmente os estados vermelho, amarelo e verde.
- **Erro encontrado:** cascata de CSS com regras de animação antigas.
- **Solução recomendada:** manter a regra final sem animação e remover estilos antigos somente após teste comparativo.
- **Status:** IMPLEMENTADO NO CÓDIGO — aguardando validação.

## Blocos de tratamento
1. Interface e visual.
2. Navegação e menus.
3. Funcionalidades dos módulos.
4. Banco de dados e sincronização.
5. Inteligência Artificial e integrações.
6. Segurança e permissões.
7. Testes e correções.

## Histórico de validação
- Captura web: código implementado; ainda sem teste real em câmera física.
- Exibição de foto no estoque após nova renderização: código implementado; ainda sem teste de navegador após recarga.
- Compatibilidade Android: chamadas e callback `getSelectedPhotoDataUrl`/`rvtecPhotoDataResult` preservados no código; teste em APK ainda pendente.
- Persistência local: IndexedDB implementada; ainda sem teste real de recarga/recuperação no navegador.
- Sintaxe: validação estática dos 8 blocos JavaScript embutidos executada; nenhum erro de sintaxe encontrado.
- Endpoint de visão `/vision`: integração implementada no cliente, contrato do servidor ainda não confirmado; resposta HTTP real não foi testada.
- Workflow: o workflow passou na revisão anterior de navegação; ainda não há execução associada ao último commit da integração de fotos.
- Não foram executados testes reais de câmera, visão, Firestore, sincronização ou responsividade nesta alteração.
- A validação automatizada não substitui testes reais de login, permissões, sincronização, abertura/encerramento de OS, relatórios e responsividade.

### EVT-WEB-004 — Referência Android correta ainda não confirmada para publicação
- **Módulo afetado:** todos os módulos / navegação.
- **Funcionalidade pendente:** reproduzir no navegador exatamente as abas e telas do aplicativo Android 1.8.7.
- **Problema encontrado:** o `index.html` do site contém uma navegação diferente do arquivo `app/src/main/assets/index.html` encontrado na branch Web atual. O primeiro contém, entre outros, Painel de Máquinas, Apontamentos e Atendimento; o segundo não os apresenta na barra principal. Também não foi localizado nessa branch o arquivo `build-input/rvtec-1.8.7-painel-maquinas.html` nem o ZIP de fonte 1.8.7 esperado.
- **Motivo pelo qual não foi concluído:** não é seguro publicar substituindo ou reorganizando abas com base em uma referência Android que não foi confirmada como a versão 1.8.7 correta.
- **Arquivos envolvidos:** `index.html`, `app/src/main/assets/index.html` e a fonte-base Android 1.8.7 ainda não localizada.
- **Dependências necessárias:** localizar no próprio repositório a fonte Android 1.8.7 exata e confirmar seu HTML/telas de referência.
- **Erro encontrado:** divergência de estrutura entre as duas fontes disponíveis; risco de remover abas ou publicar uma versão que não corresponda ao aplicativo.
- **Solução recomendada:** comparar a fonte 1.8.7 correta com o site, consolidar a navegação e os módulos sem inventar abas, executar testes de regressão e só então promover a versão para publicação.
- **Status:** BLOQUEIO REGISTRADO — nenhuma publicação feita com referência não confirmada.