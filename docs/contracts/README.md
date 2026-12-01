# Contracts (`docs/contracts`)

## Finalidade
Documentar formalmente os contratos técnicos e interfaces de comunicação entre as diferentes partes do sistema, reduzindo divergências de integração.

## Conteúdo Armazenado
- Especificações de API HTTP/REST trocadas entre `frontend/` e `backend/` (`api/`).

## Responsabilidades
- Atuar como fonte da verdade compartilhada entre backend (`app/schemas/`) e frontend (`src/services/`, `src/types/`);
- Facilitar o desenvolvimento paralelo entre frontend e backend com menos quebras de integração.

## Subdiretórios
- `api/` — Contratos HTTP/REST entre frontend e backend (OpenAPI/Swagger, exemplos de payloads, autenticação e padrões de erro).
