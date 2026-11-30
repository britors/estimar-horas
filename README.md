<p align="center">
  <img src=".claude-plugin/icon.svg" alt="Ícone do estimar-horas: um relógio ao lado de três barras de tarefas" width="128">
</p>

# estimar-horas

[Português](#português) · [English](#english)

## Português

Plugin do [Claude Code](https://claude.com/claude-code) que quebra uma demanda em tarefas e estima o **esforço em horas** de cada uma, com três pontos (PERT), contingência e **prazo em dias úteis**. As horas são de uma pessoa desenvolvedora, não do tempo da sessão do Claude.

### O que ele faz

- **Lê a demanda** como texto, arquivo ou issue do GitHub, e faz um reconhecimento rápido do código afetado quando a sessão está no repositório.
- **Quebra em tarefas, ou não.** Uma demanda pequena e coesa vira uma tarefa só. Uma maior vira fatias que se entregam sozinhas, com teto de horas por tarefa e uma lista de verificação do que costuma ser esquecido (migração, testes, revisão, deploy, documentação).
- **Estima em três pontos** (otimista, provável, pessimista), com faixas de referência por tipo de tarefa e uma justificativa por tarefa.
- **Calcula com um script, não de cabeça:** PERT por tarefa, faixa esperado / P80 / P90, contingência, fator do perfil (júnior, pleno, sênior) e dias úteis.
- **Mostra a incerteza:** avisa quando uma tarefa passa do teto ou tem incerteza alta (pessimista ≥ 3× o provável) e sugere uma investigação com tempo fixo antes.
- **Aprende com o realizado:** você registra as horas reais de cada tarefa e a calibração sugere o fator que teria acertado, no geral e por tipo.
- **Exporta em Markdown**, para anexar à issue, ao PR ou à proposta.

### Instalação

No Claude Code 2.1.275 ou mais novo, dentro de uma sessão:

```
/plugin install estimar-horas --marketplace britors/estimar-horas
```

Em versões anteriores:

```
/plugin marketplace add britors/estimar-horas
/plugin install estimar-horas@estimar-horas
```

Pela linha de comando:

```bash
claude plugin marketplace add britors/estimar-horas
claude plugin install estimar-horas@estimar-horas
```

Para atualizar: `/plugin marketplace update estimar-horas`.

### Uso

Peça em linguagem natural, por exemplo "quanto tempo leva para fazer isto?", "estime em horas a issue #42" ou "quebre esta história em tarefas e estime". Para chamar direto: `/estimar-horas:estimar-horas <demanda>`.

O resultado é uma tabela como esta:

| # | Tarefa | Otimista | Provável | Pessimista | Esperado |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | Analisar o modelo de pedidos e definir as colunas | 0,5 | 1,0 | 2,0 | 1,1 |
| 2 | Criar endpoint de exportação com filtro por período | 2,0 | 4,0 | 8,0 | 4,3 |
| 3 | Adicionar botão e download na tela de pedidos | 1,0 | 2,0 | 4,0 | 2,2 |
| 4 | Testes do endpoint e do volume máximo | 1,0 | 2,0 | 4,0 | 2,2 |
| 5 | Revisão de código e deploy | 1,0 | 1,5 | 3,0 | 1,7 |
| | **Soma** | | | | **11,4** |

- Faixa: esperado 11,4 h · P80 12,5 h · P90 13,1 h
- Total com contingência de 15% sobre o esperado: **13,1 h**
- Prazo: **2,2 dias úteis** (≈ 3) a 6,0 h produtivas por dia

Depois vêm a justificativa de cada tarefa, as premissas, o que ficou fora do escopo e os riscos.

### Configurar: `/estimar-horas:setup`

Pergunta e grava em `~/.claude/estimar-horas/config.json`:

| Parâmetro | Padrão | O que é |
| --- | --- | --- |
| `horas_dia` | 6 | horas produtivas por dia, sem reuniões e interrupções |
| `perfil` | pleno | júnior (1,5×), pleno (1,0×) ou sênior (0,8×) |
| `fator` | do perfil | fator próprio, que substitui o do perfil |
| `contingencia` | 15% | margem por risco sobre o total |
| `percentil` | esperado | total usado no prazo: esperado, P80 ou P90 |
| `teto_tarefa` | 8 h | acima disso, a tarefa é quebrada |
| `tarefas_padrao` | testes, revisão de código, deploy, documentação | entram sempre que se aplicarem |

Também dá para passar os valores direto, por exemplo `/estimar-horas:setup perfil senior horas_dia 7`, ou mudar um parâmetro só numa estimativa pedindo ao Claude.

### Calibrar com o realizado

A estimativa entregue é salva com um número. Quando as tarefas terminarem, diga ao Claude quanto cada uma levou, ou rode:

```bash
python3 .../scripts/registrar.py              # lista as estimativas salvas
python3 .../scripts/registrar.py 3 1 6 2 2,5  # estimativa 3: tarefa 1 levou 6 h, tarefa 2 levou 2,5 h
python3 .../scripts/calibrar.py               # real x estimado, por tipo, e o fator sugerido
python3 .../scripts/calibrar.py --aplicar     # grava o fator sugerido
```

O fator só é sugerido a partir de 5 tarefas com horas reais. Os dados ficam em `~/.claude/estimar-horas/` e nada sai da sua máquina.

### Os scripts, direto

Instalado como plugin, os scripts ficam em `~/.claude/plugins/marketplaces/estimar-horas/skills/estimar-horas/scripts/`.

```bash
python3 .../scripts/estimar.py \
  --tarefa "Endpoint de cadastro|2|4|8|back" --tarefa "Tela de cadastro|3|5|10|front" \
  --titulo "Cadastro de clientes" --md estimativa.md
```

Cada tarefa é `descrição|otimista|provável|pessimista[|tipo]`, em horas; `descrição|horas` vale para uma estimativa de um ponto só. Outras opções: `--arquivo` (uma tarefa por linha), `--perfil`, `--fator`, `--contingencia`, `--horas-dia`, `--percentil`, `--salvar` e `--json`.

### Estrutura

```
.claude-plugin/                     manifesto, marketplace e ícone
skills/estimar-horas/SKILL.md       como ler, quebrar, estimar e entregar
  scripts/estimar.py                PERT, faixa, contingência e prazo
  scripts/config.py                 configuração
  scripts/registrar.py              horas reais das tarefas
  scripts/calibrar.py               real x estimado e fator sugerido
  references/referencias.md         faixas por tipo de tarefa e ajustes de contexto
  references/checklist-quebra.md    regras de quebra e o que costuma ser esquecido
skills/setup/SKILL.md               /estimar-horas:setup
```

Requer Python 3.8 ou mais novo, só com a biblioteca padrão.

## English

[Claude Code](https://claude.com/claude-code) plugin that breaks a demand into tasks and estimates the **effort in hours** of each one, with three-point (PERT) estimates, contingency and a **deadline in working days**. Hours are for a human developer, not for the Claude session.

- **Breaks it down, or not:** a small, cohesive demand stays a single task; a larger one becomes deliverable slices, with a per-task hour cap and a checklist of what usually gets forgotten.
- **Three-point estimates** backed by reference ranges per task type, with a one-line rationale per task.
- **Calculated by a script:** PERT per task, expected / P80 / P90, contingency, profile factor (junior, mid, senior) and working days. Warnings for tasks above the cap or with high uncertainty.
- **Learns from actuals:** record the real hours (`scripts/registrar.py`) and `scripts/calibrar.py` suggests the factor that would have been right, overall and per task type.
- **Setup:** `/estimar-horas:setup` sets productive hours per day, profile, contingency, percentile, task cap and default tasks.

Install:

```
/plugin install estimar-horas --marketplace britors/estimar-horas
```

On older versions, run `/plugin marketplace add britors/estimar-horas` and then `/plugin install estimar-horas@estimar-horas`.

Usage: ask "how long will this take?" or "break this story into tasks and estimate it", or type `/estimar-horas:estimar-horas <demand>`.

The skill text is in Brazilian Portuguese, and Claude follows it in any language.

## Licença / License

GPL-3.0. Veja / see [LICENSE](LICENSE).
