# Spec Delta

## Purpose

Permite que estudantes autenticados apoiem dúvidas de colegas que representam a mesma dificuldade por meio de votação única e anônima, ajudando o professor a priorizar os assuntos que afetam mais pessoas na turma (US05, US10).

## ADDED Requirements

### Requirement: Apoio único por estudante em cada dúvida
The system SHALL allow an authenticated `student` in an active session to support a question with at most one vote per question, supporting toggling (adding or removing their own vote) without creating duplicate votes (US05).

#### Scenario: Estudante apoia uma dúvida pela primeira vez
- **WHEN** um estudante autenticado aciona o apoio em uma dúvida de uma sessão ativa que ainda não apoiou
- **THEN** o sistema registra o voto, incrementa `votes_count` em 1 e retorna `has_voted = true` para esse estudante

#### Scenario: Estudante remove seu próprio apoio
- **WHEN** o mesmo estudante aciona novamente o controle de apoio na dúvida que já apoiou
- **THEN** o sistema remove o voto desse estudante, decrementa `votes_count` em 1 e retorna `has_voted = false`

#### Scenario: Impedimento de voto duplicado sob requisições simultâneas
- **WHEN** um mesmo estudante dispara duas requisições concorrentes de voto para a mesma dúvida
- **THEN** a integridade de unicidade impede mais de um voto por estudante na mesma dúvida

#### Scenario: Bloqueio de votação em sessão encerrada
- **WHEN** um estudante tenta votar ou remover voto em uma dúvida pertencente a uma sessão encerrada
- **THEN** o sistema rejeita a operação e mantém a contagem inalterada

### Requirement: Visibilidade agregada e ordenação por relevância
The system SHALL display the total support count (`votes_count`) on each question for both students and the professor and SHALL allow ordering session questions by highest support count (with recency as tiebreaker) (US05).

#### Scenario: Dúvidas ordenadas por quantidade de apoios
- **WHEN** o professor ou um estudante consulta as dúvidas da sessão ordenadas por relevância
- **THEN** as dúvidas com maior `votes_count` aparecem primeiro na lista

### Requirement: Anonimato dos votantes
The system SHALL keep the identity of all voters hidden from students and professors, exposing only the aggregate `votes_count` and the requesting user's own boolean `has_voted` flag (US05, US10).

#### Scenario: Nenhum dado de votante exposto na resposta
- **WHEN** qualquer participante ou professor consulta uma dúvida ou registra um voto
- **THEN** a resposta nunca lista `user_id`, e-mail ou nomes de quem apoiou a dúvida
