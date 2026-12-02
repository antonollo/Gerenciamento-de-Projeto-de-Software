# Contrato de API — Módulo de Participação (`v0.1.0`)

Resumo operacional do contrato HTTP/REST validado para o **Marco 1.3 (US04, US05, US07 e participação da US10)**.
A especificação completa e tipada (incluindo os endpoints de fundação) está em [`openapi.json`](./openapi.json). Para autenticação, cadastro e gestão de sessões, consulte [`base-acesso-continuidade.md`](./base-acesso-continuidade.md).

---

## 1. Fronteira de Anonimato e Segurança (Risco R2)

- **Nenhum dado pessoal do autor ou dos votantes** (`author_id`, `user_id`, `email`, nome, matrícula ou lista de votantes) é exposto em qualquer payload de resposta deste módulo — tanto para estudantes quanto para professores.
- **`has_voted`** é calculado exclusivamente para o titular do token Bearer da requisição atual (para professores, será sempre `false`).
- **Isolamento por sessão:** todas as operações exigem `{session_id}` compatível com o `question_id` alvo; cruzar sessões retorna `404`.
- **Validação estrita:** payloads de entrada (`CreateQuestionRequest`, `UpdateQuestionStatusRequest`) usam `extra="forbid"` (`additionalProperties: false`), rejeitando campos extras com `422`.

---

## 2. Resumo de Endpoints (`tag: questions`)

| Método  | Rota                                                               | Acesso                | Sucesso | Erros Documentados                | Finalidade                                                                                             |
| :------ | :----------------------------------------------------------------- | :-------------------- | :------ | :-------------------------------- | :----------------------------------------------------------------------------------------------------- |
| `POST`  | `/api/v1/sessions/{session_id}/questions`                          | `student`             | `201`   | `401`, `403`, `404`, `409`, `422` | Envia dúvida anônima (`content` 5–500 chars após `trim`) em sessão ativa; nasce com status `aberta`.   |
| `GET`   | `/api/v1/sessions/{session_id}/questions`                          | Autenticado           | `200`   | `401`, `404`, `422`               | Lista dúvidas da sessão ordenadas por `sort=votes\|recent` e filtráveis por `status=all\|aberta\|visualizada\|resolvida`. |
| `POST`  | `/api/v1/sessions/{session_id}/questions/{question_id}/vote`       | `student`             | `200`   | `401`, `403`, `404`, `409`, `422` | Alterna (adiciona ou remove) o apoio único do estudante na dúvida em sessão ativa (toggle idempotente sob concorrência). |
| `PATCH` | `/api/v1/sessions/{session_id}/questions/{question_id}/status`     | `professor` (criador) | `200`   | `401`, `403`, `404`, `422`        | Atualiza o estado da dúvida entre `aberta`, `visualizada` e `resolvida` (sem resposta textual no MVP). |

### Parâmetros de Consulta (`GET /api/v1/sessions/{session_id}/questions`)

- `sort` _(opcional, padrão `votes`)_:
  - `votes` — ordena por `votes_count DESC`, desempate por `created_at DESC` e `id DESC`.
  - `recent` — ordena por `created_at DESC` e `id DESC`.
- `status` _(opcional, padrão `all`)_:
  - `all` | `aberta` | `visualizada` | `resolvida`.

---

## 3. Schemas Públicos

### Enums

- **`QuestionStatus`**: `"aberta" | "visualizada" | "resolvida"`
- **`QuestionSort`**: `"votes" | "recent"`

### Requisições

- **`CreateQuestionRequest`**:
  ```json
  {
    "content": "Qual a diferença prática entre polling leve e WebSocket neste projeto?"
  }
  ```
  _(Restrições: `minLength: 5`, `maxLength: 500` após remoção de espaços nas extremidades; `additionalProperties: false`.)_

- **`UpdateQuestionStatusRequest`**:
  ```json
  {
    "status": "visualizada"
  }
  ```
  _(Restrições: valor obrigatório de `QuestionStatus`; `additionalProperties: false`.)_

### Respostas

- **`QuestionPublicResponse`** _(retornado por `POST /questions`, `GET /questions` em lista e `PATCH /status`)_:
  ```json
  {
    "id": 12,
    "session_id": 3,
    "content": "Qual a diferença prática entre polling leve e WebSocket neste projeto?",
    "status": "aberta",
    "votes_count": 4,
    "has_voted": true,
    "created_at": "2026-12-01T15:30:00Z"
  }
  ```
  _(Nunca inclui `author_id`, `user_id`, `email`, nome ou votantes.)_

- **`VoteToggleResponse`** _(retornado por `POST /vote`)_:
  ```json
  {
    "question_id": 12,
    "votes_count": 5,
    "has_voted": true
  }
  ```

---

## 4. Notas de Integração para o Frontend (Axios + Polling)

- **Sincronização leve (US02, US07):** consultar `GET /api/v1/sessions/{session_id}/questions?sort=votes` em intervalo configurável (~8s), pausando quando a aba estiver oculta (`document.visibilityState === "hidden"`), com refresh imediato após envio, voto ou troca de estado e botão manual "Atualizar".
- **Sessão encerrada (`409 Conflict`):** `POST /questions` e `POST /vote` retornam `409` caso o professor encerre a sessão durante a aula; a leitura (`GET /questions`) continua disponível (`200`).
- **Preservação em caso de erro de rede (US02, US03):** manter o texto digitado no formulário até a confirmação `201` e preservar a última lista carregada caso um ciclo de polling falhe momentaneamente.

---

## 5. Como Reexportar o Contrato

Sempre que rotas ou schemas de participação forem evoluídos:

```bash
cd backend
uv run python scripts/export_openapi.py
```
