# Como quebrar uma demanda em tarefas

## Tarefa única ou várias?

Mantenha **uma tarefa só** quando todas estas forem verdade:

- o provável fica em até 4 h;
- a mudança é coesa: não há uma parte que faça sentido entregar sem a outra;
- não há incógnita que peça investigação antes.

Caso contrário, quebre.

## Regras da quebra

1. **Fatias verticais primeiro.** Prefira "cadastro de cliente ponta a ponta" a "todo o back-end" e "todo o front-end". Cada fatia se entrega, se testa e se revisa sozinha.
2. **Teto por tarefa.** Nenhuma tarefa passa do teto da configuração (padrão 8 h no provável). Uma tarefa acima disso esconde subtarefas: quebre de novo.
3. **Piso por tarefa.** Não crie tarefas menores que 0,5 h: junte-as a uma vizinha.
4. **Verbo + resultado.** Escreva "Criar endpoint de cadastro de cliente", não "Back-end".
5. **Incógnita vira *spike*.** Se não dá para estimar sem descobrir algo (uma API desconhecida, a causa de um bug), crie antes uma tarefa de investigação com tempo fixo e estime o resto supondo o caso provável.
6. **Sem dupla contagem.** Testes e revisão entram uma vez: ou dentro de cada tarefa, ou como tarefa própria.
7. **Dependências na ordem.** Liste as tarefas na ordem em que precisam ser feitas.

## O que costuma ser esquecido

Passe por esta lista antes de fechar a quebra. Inclua o que se aplicar à demanda:

- [ ] Análise e refinamento: tirar dúvidas, ler o código, desenhar a solução
- [ ] Migração de banco e dados existentes
- [ ] Configuração e variáveis de ambiente, segredos
- [ ] Tratamento de erros e mensagens ao usuário
- [ ] Permissões e autorização
- [ ] Testes automatizados (unidade, integração, ponta a ponta)
- [ ] Teste manual e homologação com quem pediu
- [ ] Revisão de código e ajustes pedidos
- [ ] Logs, métricas e alertas
- [ ] Deploy e verificação em produção
- [ ] Documentação e comunicação da mudança
- [ ] Compatibilidade: versões antigas de clientes, dados legados, chave para ligar e desligar a funcionalidade

## Exemplo

Demanda: "Permitir que o cliente exporte seus pedidos em CSV."

| # | Tarefa | O | P | Pe |
| ---: | --- | ---: | ---: | ---: |
| 1 | Analisar o modelo de pedidos e definir as colunas | 0,5 | 1 | 2 |
| 2 | Criar endpoint de exportação com filtro por período | 2 | 4 | 8 |
| 3 | Adicionar botão e download na tela de pedidos | 1 | 2 | 4 |
| 4 | Testes do endpoint e do volume máximo | 1 | 2 | 4 |
| 5 | Revisão de código e deploy | 1 | 1,5 | 3 |

Premissa: até 10 mil pedidos por exportação, sem processamento em segundo plano. Acima disso, a tarefa 2 vira um job assíncrono e a estimativa muda.
