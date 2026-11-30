---
name: estimar-horas
description: Esta skill deve ser usada quando o usuário pedir para "estimar horas", "quanto tempo leva", "quantas horas", "qual o esforço", "quebrar em tarefas", "estimar esta história", "estimar esta issue" ou colar uma demanda perguntando o prazo. Ela quebra a demanda em tarefas (ou mantém uma tarefa só) e estima as horas de cada uma com três pontos. This skill should be used when the user asks to "estimate hours", "how long will this take", "what is the effort", "break this into tasks" or pastes a demand asking for a deadline.
---

# Estimar o esforço em horas

Objetivo: transformar uma demanda numa lista de tarefas com horas defensáveis, mostrando a incerteza em vez de escondê-la. As horas são de **uma pessoa desenvolvedora** com o perfil da configuração, não do tempo desta sessão do Claude.

Os scripts citados ficam na pasta `scripts/`, ao lado deste SKILL.md, e as referências em `references/`. Use o caminho absoluto deles.

Para orçamento em dinheiro ou proposta comercial, isto não basta: indique o plugin de orçamento, se o usuário o tiver.

## 1. Ler a demanda

A demanda pode vir como texto, arquivo, issue ou história:

- **Texto colado:** use como está.
- **Arquivo:** leia-o inteiro.
- **Issue do GitHub** (`#123` ou URL): rode `gh issue view <número> --comments`.

Anote o que é pedido, o critério de aceite e o que está fora. Se faltar algo que muda a estimativa em mais de 50%, pergunte antes, com no máximo três perguntas. Para dúvidas menores, siga e registre uma **premissa**.

## 2. Ler o código afetado

Se a sessão está num repositório e a demanda é sobre ele, faça um reconhecimento rápido, de poucas leituras:

- onde a mudança entra (arquivos, módulos, camadas);
- se já existe algo parecido para copiar o padrão;
- se há testes, e de que tipo;
- dependências externas, migrações, configuração de deploy.

Esse contexto vale mais que qualquer tabela. Não implemente nada: só estime.

## 3. Quebrar a demanda, ou não

Siga `references/checklist-quebra.md`:

- **Tarefa única:** quando a demanda é pequena e coesa (provável de até 4 h) e não tem partes que se entreguem sozinhas.
- **Várias tarefas:** quando não é. Quebre em fatias que se possam entregar e verificar sozinhas. Nenhuma tarefa pode passar do teto da configuração (padrão 8 h no provável). Se passar, quebre de novo.

Inclua as **tarefas padrão** da configuração (testes, revisão de código, deploy, documentação) quando se aplicarem, como tarefas próprias ou dentro de cada fatia, mas nunca contadas duas vezes. Veja a configuração com `python3 scripts/config.py`.

## 4. Estimar cada tarefa em três pontos

Para cada tarefa, dê em horas:

- **otimista:** tudo dá certo e não há surpresas;
- **provável:** o caso normal, com as idas e vindas de sempre;
- **pessimista:** dá errado o que costuma dar errado (não o fim do mundo).

Estime para o perfil **pleno**: o script aplica o fator do perfil configurado. Apoie-se nas faixas de `references/referencias.md` e ajuste pelo que viu no código. Escreva uma justificativa de uma linha por tarefa. Se o pessimista ficar 3× o provável ou mais, a tarefa tem uma incógnita: considere separar um *spike* (investigação com tempo fixo) antes dela.

## 5. Calcular com o script

Não some de cabeça. Rode:

```
python3 scripts/estimar.py --salvar --titulo "<demanda>" --tarefa "descrição|otimista|provável|pessimista|tipo" [--tarefa ...]
```

- O tipo é opcional e curto: `back`, `front`, `bug`, `infra`, `apoio`. Ele permite que a calibração mostre onde as estimativas erram mais.
- Use `--salvar` na estimativa que você entrega: ela ganha um número para registrar as horas reais depois. Não salve os rascunhos.
- Com muitas tarefas, grave uma por linha num arquivo e use `--arquivo`.
- Use `--md <arquivo>` se o usuário quiser o relatório salvo.
- `--perfil`, `--contingencia`, `--horas-dia` e `--percentil` mudam a configuração só nesta estimativa, quando o usuário pedir.

O script soma pelo PERT, `(o + 4p + q) / 6`, combina os desvios em P80 e P90, aplica a contingência e converte em dias úteis. Os avisos que ele der (teto, incerteza alta) precisam ser tratados ou explicados.

## 6. Entregar

Mostre, nesta ordem:

1. A tabela do script.
2. Uma linha de justificativa por tarefa.
3. **Premissas:** o que você assumiu.
4. **Fora do escopo:** o que não está nas horas.
5. **Riscos:** o que pode estourar a estimativa e quanto.

Dê o total e o prazo como faixa (esperado a P90), não como um número só. Não arredonde para cima nem para baixo para agradar: se a estimativa ficou grande, diga por quê.

Se a estimativa foi salva, diga o número dela e como registrar as horas reais (passo 7).

Se o usuário quiser outros parâmetros (horas por dia, perfil, contingência) para todas as estimativas, indique `/estimar-horas:setup`.

## 7. Registrar o realizado e calibrar

Quando o usuário disser quanto uma tarefa levou de fato, ou pedir para comparar o estimado com o real:

- `python3 scripts/registrar.py` lista as estimativas salvas; `registrar.py <nº>` mostra as tarefas de uma delas.
- `python3 scripts/registrar.py <nº> <tarefa> <horas> [<tarefa> <horas> ...]` grava as horas reais.
- `python3 scripts/calibrar.py` compara o real com o estimado, no geral e por tipo, e sugere o fator de velocidade a partir de 5 tarefas com horas reais.

Mostre o relatório do `calibrar.py`. Só grave o fator sugerido (`calibrar.py --aplicar`) se o usuário concordar. Se um tipo de tarefa destoa dos outros, sugira ajustar as faixas dele em `references/referencias.md` em vez do fator geral.
