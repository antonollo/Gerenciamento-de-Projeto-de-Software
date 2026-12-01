# Spec Delta

## Purpose

Garante que a plataforma seja acessível por navegadores modernos de computadores e smartphones sem equipamento adicional (US01), priorizando fluxos leves e feedback claro de confirmação ou falha sob conexão limitada (US02 e US03).

## ADDED Requirements

### Requirement: Acesso web responsivo sem hardware adicional
The system SHALL operate in modern desktop and mobile web browsers without requiring native app installation or dedicated hardware, supporting interaction via keyboard, mouse, and touch (US01).

#### Scenario: Uso em smartphone e computador
- **WHEN** um estudante ou professor acessa a aplicação por navegador de celular ou computador
- **THEN** as telas principais (login, cadastro, entrada por código e visão de sessão) se adaptam ao tamanho da tela sem quebra horizontal ou elementos inacessíveis

#### Scenario: Navegação por teclado e toque
- **WHEN** um usuário navega pelos formulários e botões principais usando apenas teclado (Tab, Enter) ou toque em tela móvel
- **THEN** todos os controles interativos mantêm foco visível, rótulos acessíveis e área de toque adequada

### Requirement: Fluxos leves para conexão limitada
The system SHALL prioritize lightweight text-based screens and compact JSON payloads without requiring media uploads or heavy visual assets for core operations (US02).

#### Scenario: Operações principais sem dependência de mídia pesada
- **WHEN** um usuário realiza login, cria uma sessão ou entra por código curto
- **THEN** o fluxo é concluído apenas com dados textuais leves e respostas JSON enxutas

### Requirement: Feedback explícito de confirmação, pendência e falha de conexão
The system SHALL clearly indicate when a user action is in progress (not yet confirmed by the server), when it has been confirmed, and when a network error or timeout occurs, allowing the user to retry without losing typed input (US02, US03).

#### Scenario: Indicação de envio pendente até confirmação
- **WHEN** um usuário aciona o envio de um formulário (login, criação ou entrada em sessão) e a resposta do servidor ainda não chegou
- **THEN** a interface exibe estado explícito de carregamento/aguardando confirmação e impede envios duplicados acidentais

#### Scenario: Falha de rede ou tempo limite excedido
- **WHEN** ocorre perda de conexão ou timeout durante uma ação
- **THEN** a interface exibe mensagem clara de falha de conexão, preserva os dados digitados no formulário e oferece opção imediata de tentar novamente
