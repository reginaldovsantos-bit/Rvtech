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
- **Solução recomendada:** implementar fallback web com `input type=file`/captura, validação de tipo e tamanho, envio por endpoint seguro e persistência de URL/ID de arquivo, nunca base64 grande diretamente no documento Firestore.
- **Status:** PENDENTE — registrado; não declarar funcional no navegador.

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
- Nenhum teste de navegador foi executado nesta alteração ainda.
- O workflow do GitHub Actions deverá validar a estrutura HTML/JavaScript após o commit.
- A validação automatizada não substitui testes reais de login, permissões, sincronização, abertura/encerramento de OS, relatórios e responsividade.
