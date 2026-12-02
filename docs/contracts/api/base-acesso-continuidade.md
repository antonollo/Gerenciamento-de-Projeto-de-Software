# Contrato de API — Base de Acesso e Continuidade (`v0.1.0`)

Resumo operacional do contrato HTTP/REST validado para o **Marco 1.2 (US01, US02, US03)**.
A especificação completa e tipada para geração/alinhamento com o frontend está em [`openapi.json`](./openapi.json).

---

## 1. Convenções Gerais

- **Prefixo base:** `/api/v1`
- **Formato de carga:** `application/json` (UTF-8)
- **Documentação interativa (desenvolvimento):** `GET /docs` (SwaggerUI) e `GET /openapi.json`
- **Validação de entrada:** todos os payloads de requisição usam `extra="forbid"` (campos desconhecidos retornam `422 Unprocessable Content`).

---

## 2. Autenticação e Controle de Acesso (RBAC)

- **Esquema:** `Authorization: Bearer <access_token>` (JWT assinado com `HS256`).
- **Papéis (`UserRole`):**
  - `student` — criado por auto-cadastro restrito ao domínio `@alunos.utfpr.edu.br`.
  - `professor` — provisionado administrativamente via CLI (`backend/scripts/seed_professor.py`) com domínio `@utfpr.edu.br`.
- **Restauração de sessão (US03):** ao recarregar a página, o frontend deve validar o token armazenado consultando `GET /api/v1/auth/me`. Resposta `401` indica token ausente, inválido ou expirado.

---

## 3. Resumo de Endpoints

| Método  | Rota                                  | Tag        | Acesso                | Sucesso | Erros Documentados         | Finalidade                                                                                |
| :------ | :------------------------------------ | :--------- | :-------------------- | :------ | :------------------------- | :---------------------------------------------------------------------------------------- |
| `GET`   | `/api/v1/health`                      | `health`   | Público               | `200`   | —                          | Verificação leve de disponibilidade da API.                                               |
| `POST`  | `/api/v1/auth/register`               | `auth`     | Público               | `201`   | `409`, `422`               | Auto-cadastro discente (`@alunos.utfpr.edu.br`), fixando `role="student"`.                |
| `POST`  | `/api/v1/auth/login`                  | `auth`     | Público               | `200`   | `401`, `422`               | Autenticação institucional; retorna `{ access_token, token_type, user }`.                 |
| `GET`   | `/api/v1/auth/me`                     | `auth`     | Autenticado           | `200`   | `401`                      | Retorna `{ id, email, role, created_at }` do titular do token.                            |
| `POST`  | `/api/v1/sessions`                    | `sessions` | `professor`           | `201`   | `401`, `403`, `422`, `503` | Cria sessão ativa com `title` (3–150 caracteres) e `join_code` único de 6 caracteres.     |
| `GET`   | `/api/v1/sessions`                    | `sessions` | `professor`           | `200`   | `401`, `403`               | Lista apenas as sessões criadas pelo professor autenticado (mais recente primeiro).       |
| `GET`   | `/api/v1/sessions/join/{join_code}`   | `sessions` | Autenticado           | `200`   | `401`, `404`, `410`, `422` | Normaliza o código curto e retorna `{ id, title, join_code, is_active }` da sessão ativa. |
| `PATCH` | `/api/v1/sessions/{session_id}/close` | `sessions` | `professor` (criador) | `200`   | `401`, `403`, `404`, `422` | Encerra a sessão (`is_active=false`, preenchendo `closed_at`) de forma idempotente.       |

---

## 4. Schemas Principais

- **`UserResponse`**: `{ id: number, email: string, role: "student" | "professor", created_at: string }` _(nunca inclui `password_hash`)_.
- **`TokenResponse`**: `{ access_token: string, token_type: "bearer", user: UserResponse }`.
- **`SessionResponse`**: `{ id: number, title: string, join_code: string, is_active: boolean, professor_id: number, created_at: string, closed_at: string | null }`.
- **`SessionJoinResponse`**: `{ id: number, title: string, join_code: string, is_active: boolean }`.

---

## 5. Padrão de Erros HTTP

- **Erros de domínio/autenticação/autorização (`401`, `403`, `404`, `409`, `410`, `503`):**
  ```json
  {
    "detail": "Mensagem descritiva do erro."
  }
  ```
- **Erros de validação de schema/parâmetros (`422`):**
  - Payload de schema Pydantic inválido: `{ "detail": [ { "loc": [...], "msg": "...", "type": "..." } ] }`
  - Regra de domínio no cadastro (ex.: domínio fora de `@alunos.utfpr.edu.br`): `{ "detail": "Apenas e-mails institucionais de estudantes (@alunos.utfpr.edu.br) são permitidos." }`

---

## 6. Como Reexportar o Contrato

Sempre que rotas ou schemas do backend forem evoluídos:

```bash
cd backend
uv run python scripts/export_openapi.py
```
