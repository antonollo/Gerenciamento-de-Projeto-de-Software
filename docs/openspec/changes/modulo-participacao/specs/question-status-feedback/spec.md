# Spec Delta

## Purpose

Oferece ao professor um painel enxuto na sessão para acompanhar as dúvidas priorizadas e sinalizar o andamento entre três estados claros (`aberta`, `visualizada` e `resolvida`), propagando esse retorno de forma leve aos estudantes sem exigir respostas textuais dentro do MVP (US07, US02).

## ADDED Requirements

### Requirement: Ciclo de três estados explícitos para cada dúvida
The system SHALL represent every question with one of three mutually exclusive, clear statuses: `aberta`, `visualizada`, and `resolvida`, starting as `aberta` upon creation (US07).

#### Scenario: Exibição consistente de rótulos e estados
- **WHEN** dúvidas são exibidas na interface do estudante ou do professor
- **THEN** cada dúvida apresenta rótulo textual e indicador visual consistentes correspondentes ao seu estado atual (`aberta`, `visualizada` ou `resolvida`)

### Requirement: Alteração de estado restrita ao professor criador da sessão
The system SHALL allow only the authenticated `professor` who created the session to transition a question between `aberta`, `visualizada`, and `resolvida`, without requiring or providing in-platform text reply threads in this MVP (US07).

#### Scenario: Professor altera dúvida de aberta para visualizada e depois para resolvida
- **WHEN** o professor criador da sessão atualiza o estado de uma dúvida para `visualizada` e posteriormente para `resolvida`
- **THEN** o sistema persiste cada mudança de estado e retorna a dúvida atualizada com o novo estado

#### Scenario: Professor reabre ou alterna livremente entre os três estados válidos
- **WHEN** o professor criador altera uma dúvida de `resolvida` de volta para `aberta` ou `visualizada`
- **THEN** o sistema aceita a transição válida e persiste o estado escolhido

#### Scenario: Estudante ou outro professor tenta alterar estado de dúvida
- **WHEN** um `student` ou um `professor` que não é o criador da sessão tenta alterar o estado de uma dúvida
- **THEN** o sistema rejeita a operação com erro de autorização (`403`)

#### Scenario: Rejeição de estado inválido
- **WHEN** uma requisição tenta atribuir um estado fora de `{aberta, visualizada, resolvida}`
- **THEN** o sistema rejeita a requisição com erro de validação (`422`)

### Requirement: Propagação leve de atualizações de dúvidas, votos e estados
The system SHALL reflect new questions, updated support counts, and status transitions made by the professor to students participating in the session automatically in a lightweight manner and via manual refresh, preserving usability under limited connectivity (US07, US02).

#### Scenario: Estudante visualiza mudança de estado feita pelo professor
- **WHEN** o professor altera o estado de uma dúvida para `visualizada` ou `resolvida`
- **THEN** os estudantes conectados à mesma sessão passam a ver o novo estado no próximo ciclo de atualização periódica ou ao acionar a atualização manual, sem precisar recarregar a página inteira

#### Scenario: Falha momentânea na atualização periódica
- **WHEN** uma requisição periódica de sincronização falha por oscilação de rede
- **THEN** a interface mantém visíveis as dúvidas já carregadas, sinaliza discretamente a instabilidade de conexão e tenta sincronizar novamente no ciclo seguinte ou por ação manual
