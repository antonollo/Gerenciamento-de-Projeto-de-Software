# Spec Delta

## Purpose

Gerencia o ciclo de vida das sessões de aula — criação, ingresso controlado por código curto, consulta e encerramento — garantindo que apenas usuários autenticados participem e que o estado da sessão persista após recarregamento ou reconexão (US03).

## ADDED Requirements

### Requirement: Criação de sessão de aula pelo professor
The system SHALL allow an authenticated `professor` to create a classroom session with a title, automatically generating a unique short join code (`join_code`) and marking the session as active.

#### Scenario: Professor cria sessão ativa
- **WHEN** um professor autenticado solicita a criação de uma nova sessão informando um título válido
- **THEN** o sistema persiste a sessão no banco como ativa, associa o professor como criador e retorna os dados da sessão incluindo um `join_code` único e curto

#### Scenario: Listagem de sessões criadas pelo professor
- **WHEN** um professor autenticado solicita a lista de suas sessões
- **THEN** o sistema retorna as sessões criadas por aquele professor com título, `join_code`, estado (`ativa` ou `encerrada`) e data de criação

### Requirement: Ingresso de participante autenticado por código curto
The system SHALL allow any authenticated user (`student` or `professor`) to resolve and enter an active classroom session using its `join_code`, denying entry to unauthenticated visitors or inactive/nonexistent codes.

#### Scenario: Estudante autenticado entra em sessão ativa
- **WHEN** um estudante autenticado informa um `join_code` correspondente a uma sessão ativa
- **THEN** o sistema retorna os metadados públicos da sessão (`id`, `title`, `join_code`, `is_active`) permitindo o acesso à sala

#### Scenario: Tentativa de entrada com código inexistente
- **WHEN** um usuário autenticado informa um `join_code` que não existe
- **THEN** o sistema retorna erro `404` indicando que a sessão não foi encontrada

#### Scenario: Tentativa de entrada em sessão encerrada
- **WHEN** um estudante autenticado tenta ingressar em uma sessão já encerrada pelo professor
- **THEN** o sistema informa que a sessão está encerrada e impede novas participações

### Requirement: Encerramento de sessão pelo professor criador
The system SHALL allow the `professor` who created a session to close it, persisting the closed status so that no further modifications occur in that session.

#### Scenario: Professor encerra a própria sessão
- **WHEN** o professor criador solicita o encerramento de uma sessão ativa
- **THEN** o sistema persiste `is_active = false` e retorna a sessão atualizada

#### Scenario: Outro professor tenta encerrar sessão alheia
- **WHEN** um professor autenticado tenta encerrar uma sessão criada por outro professor
- **THEN** o sistema rejeita a operação com erro de autorização (`403`)

### Requirement: Persistência e continuidade da sessão após recarregamento
The system SHALL persist created sessions and their active/closed status durably so that refreshing the browser or reconnecting restores the exact current state of the session (US03).

#### Scenario: Recarregamento de página durante a aula
- **WHEN** um professor ou estudante recarrega o navegador enquanto está em uma sessão ativa
- **THEN** a aplicação restaura a autenticação e recarrega os dados persistidos da sessão sem perder o contexto da aula
