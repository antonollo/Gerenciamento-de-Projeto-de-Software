# Design

## Context

Veja `proposal.md` para a motivação e escopo do Marco 1.3 (Módulo de Participação — US04, US05, US07 e parte de participação da US10). Esta change pressupõe a fundação de `base-acesso-continuidade` já implementada e validada (`User`, `Session`, `AuthProvider` + JWT, RBAC, SQLite + SQLAlchemy, Axios centralizado e casca React/shadcn/ui).

## Goals / Non-Goals

**Goals:**
- Estender o banco SQLite/SQLAlchemy com as tabelas `questions` e `votes` mantendo integridade referencial e unicidade de voto (`UNIQUE(question_id, user_id)`).
- Garantir uma fronteira de privacidade intransponível (Risco R2) entre `app/models/` (onde `author_id` e `user_id` existem para integridade) e `app/schemas/responses/` (onde nenhum identificador pessoal jamais é serializado).
- Disponibilizar no painel enxuto do professor a leitura das dúvidas priorizadas por apoios e o seletor dos 3 estados (`aberta`, `visualizada`, `resolvida`).
- Sincronizar dúvidas, votos e estados para os estudantes usando polling leve com Axios, tolerante a quedas breves de Wi-Fi em sala (US02).
- Seguir o fluxo linear de agentes para manter o contexto enxuto e evitar retrabalho.

**Non-Goals:**
- Comentários ou respostas textuais do professor dentro da plataforma (o professor responde oralmente em sala ou em canal externo independente do MVP).
- Agrupamento semântico de dúvidas via LLM e painel analítico por tópicos (Fase 1.4).
- Moderação/ocultação de conteúdo inadequado e gestão de termos completos de privacidade (Fase 1.5).
- WebSockets ou SSE nesta versão enxuta.

## Decisions

### 1. Fronteira de anonimato em camadas (`models/` vs `schemas/responses/`)
- **Escolha:** `Question` guarda `author_id` (FK para `users.id`) e `Vote` guarda `(question_id, user_id)` com chave única composta `UNIQUE(question_id, user_id)`. Entretanto, **todos** os endpoints de leitura, criação, voto e atualização de estado retornam exclusivamente o schema Pydantic `QuestionPublicResponse`:
  ```json
  {
    "id": "uuid-ou-int",
    "session_id": "uuid-ou-int",
    "content": "Texto da duvida",
    "status": "aberta | visualizada | resolvida",
    "votes_count": 4,
    "has_voted": true,
    "created_at": "2026-12-01T12:00:00Z"
  }
  ```
- **Alternativa considerada:** Não armazenar `author_id` em `questions` ou expor um pseudônimo fixo por aluno.
- **Motivo:** Manter `author_id` apenas no banco (nunca nos DTOs de saída nem em logs de acesso) prepara auditoria técnica/moderação futura sem vazar identidade para turma ou docente; e evitar pseudônimos persistentes reduz risco de reidentificação cruzando mensagens. `has_voted` é calculado exclusivamente para o `current_user.id` da requisição atual.

### 2. Voto único via endpoint de alternância (toggle) com constraint no banco
- **Escolha:** `POST /api/v1/sessions/{session_id}/questions/{question_id}/vote` alterna o voto do estudante autenticado (insere se não existe; remove se já existe), apoiado por `UNIQUE(question_id, user_id)` na tabela `votes` para proteger contra condições de corrida (cliques duplos simultâneos).
- **Alternativa considerada:** Endpoints separados `POST /vote` e `DELETE /vote` ou contador mantido em memória.
- **Motivo:** Um único endpoint de toggle simplifica o cliente Axios, e a constraint `UNIQUE` no SQLite garante consistência real mesmo sob cliques repetidos em conexões lentas.

### 3. Enum de 3 estados para US07 (`aberta`, `visualizada`, `resolvida`)
- **Escolha:** `QuestionStatus(str, Enum)` com valores `aberta`, `visualizada` e `resolvida`, persistidos na coluna `status` de `questions` (default `aberta`), atualizável via `PATCH /api/v1/sessions/{session_id}/questions/{question_id}/status` apenas pelo professor criador da sessão.
- **Alternativa considerada:** Apenas 2 estados (`aberta` e `resolvida`).
- **Motivo:** O custo de implementação é idêntico (um valor a mais no `Enum`), mas entrega o feedback intermediário desejado na US07 quando o professor já visualizou a dúvida e vai abordá-la oralmente/em vídeo.

### 4. Sincronização leve por Polling (em vez de WebSockets/SSE)
- **Escolha:** Hook dedicado no frontend (`useSessionQuestions`) usando Axios para buscar `GET /api/v1/sessions/{session_id}/questions?sort=votes` a cada **8 segundos** (pausando automaticamente quando a aba está oculta via `document.visibilityState`), somado a:
  - refresh imediato após o usuário enviar uma dúvida, votar ou (como professor) mudar um estado;
  - botão manual "Atualizar" visível na barra da sessão;
  - preservação da lista anterior na tela caso um ciclo de polling falhe por oscilação de Wi-Fi.
- **Alternativa considerada:** WebSockets ou Server-Sent Events (SSE).
- **Motivo:** Elimina complexidade de reconexão stateful, proxies/free-tier timeouts e testes assíncronos complexos; payloads JSON de 20–50 dúvidas textuais consomem poucos kilobytes (US02).

### 5. Estrutura de endpoints de participação (REST)
- `POST /api/v1/sessions/{session_id}/questions` — `[student]` cria dúvida anônima em sessão ativa (`content` com limite razoável, ex.: 5 a 500 caracteres).
- `GET /api/v1/sessions/{session_id}/questions?sort=votes|recent&status=all|aberta|visualizada|resolvida` — `[autenticado]` lista dúvidas da sessão sem dados pessoais, ordenadas por `votes_count DESC, created_at DESC` (padrão `votes`) ou `created_at DESC` (`recent`).
- `POST /api/v1/sessions/{session_id}/questions/{question_id}/vote` — `[student]` alterna o apoio único na dúvida (sessão ativa) e retorna `{ question_id, votes_count, has_voted }`.
- `PATCH /api/v1/sessions/{session_id}/questions/{question_id}/status` — `[professor criador]` altera `status` entre `aberta`, `visualizada` e `resolvida` e retorna `QuestionPublicResponse`.

### 6. Orquestração linear de agentes para execução
Mantendo a mesma modalidade linear econômica da fundação:
1. **Agente Backend (Dúvidas, Votação e Estados):** implementa modelos `Question` e `Vote`, schemas públicos estritos, serviços, rotas REST e testes unitários/integração (`pytest`).
2. **Agente QA Backend (Anonimato e Segurança — R2):** escreve e executa testes adversariais específicos de privacidade e autorização (garantindo ausência absoluta de `author_id`/e-mail/votantes em qualquer payload, bloqueio de votos duplicados e proteção de mudança de estado ao professor criador); ao aprovar, atualiza `docs/contracts/api/openapi.json` e o guia resumido.
3. **Agente Frontend (Participação + Axios):** consome o contrato atualizado via Axios, implementa a tela completa de sessão do estudante (envio anônimo com aviso + lista + votação + polling) e a tela mínima do professor (lista priorizada + seletor de 3 estados + filtro rápido por estado).
4. **Agente QA Frontend (Visual e UX):** valida o fluxo completo entre duas contas (estudante + professor), clareza do aviso de anonimato, diferenciação visual dos 3 estados, responsividade mobile/desktop, teclado/toque e comportamento sob queda de rede.

## Risks / Trade-offs

- **[Vazamento acidental de identidade em resposta ou log — Risco R2]** → Usar `response_model=QuestionPublicResponse` obrigatório em todas as rotas de dúvida, proibir serialização direta de objetos ORM, evitar logar `author_id` junto ao texto da dúvida e exigir teste automatizado no QA Backend inspecionando todas as chaves do JSON retornado.
- **[Duplicação de envio quando o estudante clica duas vezes em conexão lenta]** → Desabilitar botão de envio enquanto a requisição está pendente (`isSubmitting`), exibir feedback claro de "Enviando..." e preservar o texto no campo apenas se houver erro (limpando após confirmação `201`).
- **[Latência de até 8s no polling para ver mudança de estado]** → Mitigada pelo botão manual "Atualizar" e pelo refresh imediato após ações do próprio usuário; intervalo configurável via constante no frontend.
- **[Escopo de respostas textuais vazar para o MVP]** → Reforçado nos critérios de aceitação e na UI do professor (foco exclusivo em leitura ordenada + mudança de estado `aberta` / `visualizada` / `resolvida`).
