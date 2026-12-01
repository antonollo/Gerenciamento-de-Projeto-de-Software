# Proposal

## Why

Com a base de autenticação institucional, sessões persistentes e casca web entregue pela change `base-acesso-continuidade`, precisamos agora entregar o núcleo de valor do MVP (Marco 1.3 — US04, US05, US07 e participação da US10): um canal simples e psicologicamente seguro para que estudantes enviem dúvidas sem exposição pública, apoiem dúvidas coletivas por votação e acompanhem o retorno do professor em tempo real durante a aula.

## What Changes

- Implementar o envio simples e anônimo de dúvidas textuais dentro de uma sessão de aula ativa, exibindo aviso explícito de anonimato antes do envio e garantindo que nenhum dado pessoal (`author_id`, nome, e-mail ou matrícula) seja exposto nas respostas da API ou na interface (US04, US10, Risco R2).
- Implementar o sistema de apoio por votação única por estudante em cada dúvida (`toggle` ou voto único idempotente), com contagem agregada visível, ordenação por relevância (mais apoiadas) e sem expor publicamente quem votou (US05).
- Implementar o controle de estado das dúvidas pelo professor criador da sessão — alternando entre `aberta`, `visualizada` e `resolvida` — e refletir essas atualizações aos estudantes via polling leve na interface (US07, US02).
- Entregar o painel enxuto do professor dentro da sessão para ler as dúvidas ordenadas por apoio e atualizar seus estados, mantendo a resposta pedagógica acontecendo fora da plataforma (em sala ou por canal externo como vídeo).
- **Fora de escopo desta change:** respostas/comentários textuais dentro da plataforma, agrupamento de dúvidas por LLM e painel analítico por tópicos (Fase 1.4 — US06, US08), moderação de conteúdo e termos completos de LGPD (Fase 1.5 — US09, US10 complementar) e atribuição automática de nota.

## Capabilities

### New Capabilities

- `anonymous-questions`: Envio, persistência e listagem de dúvidas textuais em uma sessão ativa preservando o anonimato do autor perante todos os participantes e o docente (US04, US03, US10).
- `question-voting`: Manifestação de apoio único por estudante em dúvidas existentes, alternância/remoção do próprio apoio, contagem agregada, ordenação por relevância e ocultação da identidade dos votantes (US05, US10).
- `question-status-feedback`: Gestão dos estados da dúvida (`aberta`, `visualizada`, `resolvida`) no painel enxuto do professor e propagação leve dessas mudanças para a turma durante a sessão (US07, US02).

### Modified Capabilities

<!-- Nenhuma capability existente está sendo modificada; esta change depende funcionalmente da fundação definida em `base-acesso-continuidade`. -->

## Impact

- **Dependência direta:** requer a change `base-acesso-continuidade` implementada e validada (`User`, `Session`, `AuthProvider`, RBAC, SQLite + SQLAlchemy e cliente Axios).
- **Backend (`backend/`):** novos modelos ORM (`Question`, `Vote`), schemas estritamente higienizados em `app/schemas/responses/`, serviços de participação e endpoints REST de dúvidas, votos e alteração de estado, além da suíte de testes de anonimato/segurança.
- **Contratos (`docs/contracts/api/`):** atualização incremental de `openapi.json` e resumo de contrato com os endpoints de participação.
- **Frontend (`frontend/`):** tela completa da sessão do estudante (formulário anônimo com estado pendente/erro, lista ordenada com votação e badges de estado + polling leve) e tela mínima da sessão do professor (lista ordenada com seletor de estado `aberta` / `visualizada` / `resolvida`).
