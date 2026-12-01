# Spec Delta

## Purpose

Permite que estudantes autenticados enviem dúvidas textuais de forma simples e anônima em uma sessão de aula ativa, garantindo persistência das contribuições e proteção estrita da identidade do autor perante colegas e docente (US03, US04, US10).

## ADDED Requirements

### Requirement: Envio simples e anônimo de dúvida em sessão ativa
The system SHALL allow an authenticated `student` in an active classroom session to submit a text question without requiring media uploads, persisting the question in the session with initial status `aberta` (US02, US03, US04).

#### Scenario: Estudante envia dúvida válida em sessão ativa
- **WHEN** um estudante autenticado envia um texto de dúvida não vazio dentro dos limites de tamanho em uma sessão ativa
- **THEN** o sistema persiste a dúvida com estado inicial `aberta`, vincula internamente a autoria apenas para integridade do sistema e retorna a dúvida criada sem qualquer identificador pessoal do autor

#### Scenario: Rejeição de dúvida vazia ou em sessão encerrada
- **WHEN** um estudante tenta enviar uma dúvida vazia/apenas espaços ou tenta publicar em uma sessão já encerrada (`is_active = false`)
- **THEN** o sistema rejeita o envio com erro de validação ou conflito e não persiste a dúvida

### Requirement: Aviso explícito de anonimato antes do envio
The system SHALL inform the student clearly on the submission interface, prior to sending, that the published question will be displayed anonymously to other participants and to the professor (US04).

#### Scenario: Indicação visual de anonimato no formulário
- **WHEN** um estudante acessa a tela de envio de dúvida de uma sessão ativa
- **THEN** a interface apresenta ação direta para escrever e enviar a dúvida acompanhada de indicação clara de que a publicação será exibida de forma anônima

### Requirement: Proteção estrita da identidade do autor nas respostas e telas
The system SHALL never expose the question author's user ID, name, institutional email, student registration number, or any other personal identifier in any question creation, listing, or detail response visible to students or professors (US04, US10).

#### Scenario: Listagem de dúvidas sem exposição de identidade
- **WHEN** qualquer estudante ou professor consulta a lista de dúvidas de uma sessão
- **THEN** cada item retornado contém exclusivamente dados públicos da dúvida (`id`, `content`, `status`, `votes_count`, `has_voted`, `created_at`) e nunca inclui `author_id`, `email`, nome ou matrícula

### Requirement: Persistência e indicação de confirmação no envio de dúvidas
The system SHALL preserve confirmed questions across page reloads and SHALL indicate clearly on the client when a question submission is pending confirmation or failed due to connection error, without losing the typed text (US02, US03).

#### Scenario: Dúvida confirmada permanece após recarregamento
- **WHEN** uma dúvida é confirmada pelo servidor e o estudante ou professor recarrega a página
- **THEN** a dúvida continua visível na sessão com seu texto, contagem de apoios e estado atual

#### Scenario: Falha de rede ao enviar dúvida
- **WHEN** a conexão cai ou excede o tempo limite durante o envio de uma dúvida
- **THEN** a interface informa que o envio ainda não foi confirmado, mantém o texto digitado no campo e permite nova tentativa

### Requirement: Não atribuição automática de nota acadêmica
The system SHALL treat question submissions and votes solely as classroom participation channels and SHALL NOT compute or assign academic grades or public student rankings based on participation (US10).

#### Scenario: Participação sem ranking público ou pontuação de nota
- **WHEN** estudantes enviam dúvidas ou apoiam dúvidas existentes na sessão
- **THEN** o sistema não exibe rankings individuais de alunos nem associa pontuação de nota acadêmica às interações
