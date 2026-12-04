# Solução TIC para Participação e Engajamento em Sala de Aula

Projeto da disciplina de Gerenciamento de Projeto de Software da UTFPR. A proposta é oferecer um canal web complementar à participação oral em sala, no qual estudantes possam enviar dúvidas de forma anônima, apoiar dúvidas de colegas e acompanhar seu estado.

A API em FastAPI oferece autenticação local com validação de domínio, sessões de aula com código curto, dúvidas anônimas, apoios e estados, com persistência em SQLite. A interface web em React consome essa API: estudantes entram por código, enviam e apoiam dúvidas; professores criam sessões, acompanham as dúvidas mais apoiadas e alteram seus estados.

## Equipe

- [Felipe de Almeida Bueno](https://github.com/fwlipebueno) — Scrum Master
- [Lucas de Lima Quaglia](https://github.com/lucasgja10) — Product Owner
- [Antonio Gabriel Nunes Martins](https://github.com/antonollo) — desenvolvimento
- [João Vitor Angelim Nogueira](https://github.com/VitorAngN) — desenvolvimento

## Execução local

Com Python 3.12 ou superior e `uv`, defina `JWT_SECRET_KEY` em `backend/.env` com um valor aleatório de pelo menos 32 caracteres. A partir de `backend/`, execute:

```sh
uv run uvicorn app.main:app
```

A documentação interativa da API fica em [`/docs`](http://127.0.0.1:8000/docs). No mesmo diretório, rode `uv run pytest` para executar os testes.

Com o backend rodando e Node.js 20 ou superior, a partir de `frontend/`:

```sh
npm install
npm run dev
```

A interface abre em [`http://localhost:5173`](http://localhost:5173). Contas de professor são criadas com `uv run python scripts/seed_professor.py` (veja o [README do backend](./backend/README.md)).

[Backend](./backend/README.md) · [Frontend](./frontend/README.md) · [Documentação do projeto](./docs/README.md)
