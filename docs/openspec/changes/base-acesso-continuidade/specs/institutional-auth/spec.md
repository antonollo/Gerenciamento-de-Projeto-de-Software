# Spec Delta

## Purpose

Garante que apenas membros autenticados da comunidade institucional da UTFPR acessem sessões de aula e que permissões de estudante e professor sejam estritamente separadas, impedindo acesso externo mesmo em caso de vazamento de códigos ou links.

## ADDED Requirements

### Requirement: Cadastro de estudante com e-mail institucional
The system SHALL allow self-registration exclusively for accounts using an accepted UTFPR student institutional email domain (`@alunos.utfpr.edu.br`), assigning the `student` role automatically and rejecting duplicate emails or non-institutional domains.

#### Scenario: Cadastro bem-sucedido de estudante
- **WHEN** um usuário envia um e-mail válido do domínio `@alunos.utfpr.edu.br` e uma senha que atende aos critérios mínimos de segurança
- **THEN** o sistema cria a conta com o papel `student`, armazena a senha protegida por hash criptográfico e retorna confirmação sem expor a senha ou seu hash

#### Scenario: Rejeição de domínio não institucional
- **WHEN** um usuário tenta se cadastrar com um e-mail fora do domínio institucional aceito (por exemplo, `@gmail.com`)
- **THEN** o sistema rejeita o cadastro com erro de validação e não cria a conta

#### Scenario: Impedimento de escalonamento de privilégio no autocadastro
- **WHEN** uma requisição de autocadastro tenta informar o papel `professor` ou qualquer papel elevado
- **THEN** o sistema ignora ou rejeita o papel informado e nunca cria uma conta com privilégios de docente por autocadastro aberto

### Requirement: Autenticação institucional e emissão de credencial de sessão
The system SHALL authenticate registered users (`student` and `professor`) via institutional email and password, issuing a signed, time-bounded access token that identifies the user and their role to the backend.

#### Scenario: Login válido
- **WHEN** um usuário cadastrado envia e-mail institucional e senha corretos
- **THEN** o sistema retorna um token de acesso válido junto com os dados mínimos da própria conta (`id`, `email`, `role`)

#### Scenario: Credenciais inválidas
- **WHEN** um usuário envia e-mail inexistente ou senha incorreta
- **THEN** o sistema retorna erro de autenticação (`401`) com mensagem genérica que não revela se o e-mail está cadastrado

### Requirement: Proteção de rotas por autenticação e papel (RBAC)
The system SHALL require a valid access token for all classroom session endpoints and SHALL enforce role-based access control distinguishing `professor` actions from `student` actions.

#### Scenario: Acesso não autenticado rejeitado
- **WHEN** um cliente sem token válido (ou com token expirado/adulterado) tenta acessar qualquer recurso protegido de sessão
- **THEN** o sistema rejeita a requisição com erro de autenticação (`401`)

#### Scenario: Estudante tenta executar ação exclusiva de professor
- **WHEN** um usuário autenticado com papel `student` tenta criar ou encerrar uma sessão de aula
- **THEN** o sistema rejeita a requisição com erro de autorização (`403`)

### Requirement: Consulta da própria identidade autenticada
The system SHALL allow an authenticated user to retrieve their own profile summary (`id`, `email`, `role`) to restore session state after page reload without exposing sensitive credentials.

#### Scenario: Restauração de identidade após recarregamento
- **WHEN** o cliente envia uma requisição autenticada para consultar o usuário atual com token válido
- **THEN** o sistema retorna `id`, `email` e `role` do usuário autenticado, sem incluir senha ou dados de outros usuários
