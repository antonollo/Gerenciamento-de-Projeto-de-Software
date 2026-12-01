# Solução TIC para Engajamento de Alunos em Disciplinas da UTFPR:

Repositório para o desenvolvimento de Solução TIC para Engajamento de Alunos em Disciplinas da UTFPR.

## Premissas do Repositório

1. **Monorepo:** `backend/`, `frontend/` e `docs/` versionados juntos no mesmo repositório;
2. **Backend:** Padrão voltado para **Python + FastAPI + uv**, contemplando esquema de segurança, conexões (banco de dados e integrações externas), serviços de LLMs e testes automatizados;
3. **Frontend:** Padrão voltado para **React + React-Router + TypeScript + TailwindCSS + shadcn/ui**, contemplando esquemas de conexão com o backend e espaço preparado para testes automatizados;
4. **Documentação (`docs/`):** Centralização dos artefatos de Gestão (inspiração PMBOK), Especificações (SDD) e Contratos.

## Pilares do Projeto

| Diretório   | Papel no Monorepo                                                                             | Documentação                               |
| :---------- | :-------------------------------------------------------------------------------------------- | :----------------------------------------- |
| `backend/`  | API, regras de negócio, segurança e conexões (FastAPI + uv)                                   | [backend/README.md](./backend/README.md)   |
| `frontend/` | Interface web, rotas, componentes e comunicação com a API (React + TS + Tailwind + shadcn/ui) | [frontend/README.md](./frontend/README.md) |
| `docs/`     | Artefatos centralizados de gestão, especificações (SDD) e contratos                           | [docs/README.md](./docs/README.md)         |

## Convenção de Documentação da Estrutura

- **Diretórios principais:** Possuem um `README.md` descrevendo finalidade, conteúdo armazenado, responsabilidades e mapa de subdiretórios.
- **Subdiretórios:** Não possuem documentação própria; contêm exclusivamente um arquivo `.gitkeep` para preservação da estrutura no Git até que recebam arquivos reais do projeto.
