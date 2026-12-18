# RVTEC — integração seletiva dos melhores recursos do GitHub

Data da auditoria: 2026-12-07
Base de integração: `main`
Branch de trabalho: `integration/rvtec-melhores-recursos-20261207`

## Regra de preservação
- Não alterar a `main` diretamente.
- Não mesclar branches antigas inteiras: várias estão centenas de commits atrás da main.
- Integrar mudanças por módulo, com comparação de arquivos, testes e aprovação.
- Não substituir dados locais por uma cópia remota sem detectar conflito.
- Não declarar um módulo concluído apenas porque o APK compilou.

## Recursos selecionados

### Base funcional 1.8.7
Manter como referência funcional da linha atual:
- interface de manutenção e máquinas;
- OS, paradas, QR Code e histórico;
- integração OpenRouter;
- login Firebase e perfis.

### Melhorias já incorporadas à main
Confirmadas por PRs merged:
- PR #14: autenticação e autorização do Worker OpenRouter;
- PR #13: catálogo reduzido a três modelos e chamadas sequenciais;
- PR #11: especialidades e direcionamento automático de técnico;
- PR #15: listener Firestore em tempo real entre dispositivos.

Atenção: o PR #15 usa um documento agregado `rvtec_data/main`. O listener substitui o banco local pelo estado remoto. Isso pode perder alterações locais concorrentes. Antes de considerar sincronização multiusuário pronta, implementar detecção de versão/conflito e fila de alterações por registro.

### Recursos úteis ainda em branches/PRs
- PR #16: alerta visual de OS por 10 segundos; depende de validação contra o código atual e não deve ser mesclado sem teste.
- PR #2: fundação Android nativa Kotlin/Compose e testes unitários.
- PR #5: mapeamento seletivo de dados legados 1.8.5 para modelos nativos.
- PR #6: centralização visual do painel.
- PR #9: telas de preventivas e relatórios.
- PR #4: modelos nativos para memória técnica, estoque, equipe, notificações e configurações.

Esses PRs da linha 2.0 usam bases antigas e não devem ser mesclados diretamente à main.

## Arquitetura-alvo para App ↔ PC
1. Android grava localmente primeiro (Room/SQLite).
2. Cada alteração recebe ID único, versão, usuário, dispositivo e timestamp.
3. Uma fila local envia alterações pendentes por API autenticada.
4. O servidor valida permissões e aplica operações idempotentes.
5. O PC consulta o banco central e recebe atualizações em tempo real.
6. Conflitos são detectados e apresentados; nenhuma cópia completa sobrescreve silenciosamente outra.
7. Anexos são armazenados fora do documento principal, com metadados e hash.

## Ordem de implementação e critérios de aceite

### Fase 1 — proteger sincronização (bloqueador)
- preservar backup local antes de qualquer reconciliação;
- impedir aplicação automática de snapshot remoto quando houver alterações locais pendentes;
- introduzir versão/revisão do servidor;
- registrar conflitos e permitir recuperação;
- testar dois aparelhos alterando registros diferentes e o mesmo registro.

Aceite: nenhuma alteração local desaparece nos cenários de teste; reconexão não duplica OS/apontamentos.

### Fase 2 — validar autenticação e IA
- testar login, perfil ativo e permissões;
- testar Worker /health, /models e /chat;
- testar token expirado, usuário inativo, falta de rede e erro do provedor;
- não expor chaves no APK ou no repositório.

Aceite: chamadas reais autenticadas funcionam no aparelho e erros são exibidos claramente.

### Fase 3 — consolidar Android 2.0
- portar recursos por módulo, não copiar branches inteiras;
- substituir persistência JSON em SharedPreferences por Room;
- preservar IDs e vínculos máquina → parada → OS → apontamentos;
- migrar com backup, prévia, contagem e validação;
- manter 1.8.7 instalável até aprovação da 2.0.

Aceite: testes unitários, teste de migração e teste em aparelho físico aprovados.

### Fase 4 — painel do PC
- painel web autenticado ligado ao mesmo backend;
- visão de máquinas paradas, OS abertas, técnico responsável e histórico;
- filtros por máquina, turno, especialidade e período;
- atualização em tempo real sem sobrescrita de dados.

Aceite: abrir/atualizar OS no Android reflete no PC e vice-versa, com auditoria.

### Fase 5 — módulos e experiência
- preservar cartões de estados: vermelho aguardando atendimento, amarelo em atendimento, verde liberada;
- alerta de OS conforme regra definida de 10 segundos até aceite;
- preventivas, relatórios, memória técnica e estoque;
- QR Code e anexos;
- relatórios MTBF, MTTR, disponibilidade e paradas com calendário de turnos.

## Situação
Este documento registra a seleção e a estratégia. Não altera o APK, não modifica dados Firebase e não declara a sincronização corrigida. Cada fase só será marcada como concluída após código, build e testes funcionais verificáveis.
