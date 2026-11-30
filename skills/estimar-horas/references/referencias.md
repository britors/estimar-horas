# Faixas de referência por tipo de tarefa

Horas de uma pessoa desenvolvedora **plena**, num projeto que ela já conhece, com o padrão do código já estabelecido. São pontos de partida: o que você vir no código vale mais que esta tabela. Cada faixa é otimista / provável / pessimista e já inclui os testes automatizados da própria tarefa.

## Back-end

| Tarefa | O | P | Pe |
| --- | ---: | ---: | ---: |
| Endpoint simples (leitura, sem regra de negócio) | 1 | 2 | 4 |
| Endpoint com validação e regra de negócio | 2 | 4 | 8 |
| CRUD completo de uma entidade (4 a 5 endpoints) | 4 | 8 | 14 |
| Migração de banco simples (tabela ou coluna nova) | 0,5 | 1 | 3 |
| Migração com transformação de dados existentes | 2 | 4 | 10 |
| Integração com API externa documentada | 4 | 8 | 16 |
| Integração com API externa mal documentada | 8 | 16 | 32 |
| Job agendado ou consumidor de fila | 2 | 4 | 8 |
| Autenticação ou autorização nova | 4 | 8 | 16 |
| Relatório ou exportação (CSV, PDF) | 2 | 5 | 10 |

## Front-end

| Tarefa | O | P | Pe |
| --- | ---: | ---: | ---: |
| Ajuste visual ou de texto | 0,5 | 1 | 2 |
| Componente simples reaproveitável | 1 | 3 | 6 |
| Formulário com validação | 2 | 4 | 8 |
| Tela de listagem com filtro e paginação | 3 | 6 | 12 |
| Tela nova com integração à API | 4 | 8 | 14 |
| Fluxo de várias telas (assistente, checkout) | 8 | 16 | 28 |

## Correções e manutenção

| Tarefa | O | P | Pe |
| --- | ---: | ---: | ---: |
| Bug com causa conhecida e reprodução fácil | 0,5 | 2 | 4 |
| Bug sem causa conhecida | 2 | 6 | 16 |
| Bug intermitente ou de concorrência | 4 | 12 | 32 |
| Atualização de dependência sem quebra | 0,5 | 1 | 3 |
| Atualização de dependência com quebra de API | 4 | 8 | 20 |
| Refatoração localizada (um módulo) | 2 | 4 | 10 |

## Tarefas de apoio

| Tarefa | O | P | Pe |
| --- | ---: | ---: | ---: |
| Análise e refinamento da demanda | 1 | 2 | 4 |
| *Spike*: investigação com tempo fixo | — | o tempo fixado | — |
| Testes de ponta a ponta de um fluxo | 2 | 4 | 8 |
| Revisão de código e ajustes pedidos | 10% | 15% | 25% |
| Deploy com pipeline já pronto | 0,5 | 1 | 2 |
| Primeiro deploy ou pipeline novo | 4 | 8 | 16 |
| Documentação (README, manual, ADR) | 1 | 2 | 4 |

A revisão de código é um percentual das horas de implementação que ela revisa.

## Ajustes de contexto

Multiplique a faixa quando o contexto pedir. Os ajustes se acumulam, mas um total acima de 2× indica que a tarefa precisa ser investigada antes (*spike*).

| Contexto | Fator |
| --- | ---: |
| Código legado sem testes | 1,3 a 1,5 |
| Tecnologia nova para a equipe | 1,5 a 2 |
| Requisitos vagos ou em discussão | 1,3 a 1,5 |
| Depende de outra equipe ou de terceiros | 1,2 a 1,5 no pessimista |
| Projeto novo, sem padrão estabelecido | 1,2 a 1,3 |
| Exige alta disponibilidade ou dados sensíveis | 1,2 a 1,4 |

O perfil de quem executa (júnior, pleno, sênior) **não** entra aqui: o script aplica o fator do perfil da configuração.
