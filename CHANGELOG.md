# Changelog

## 1.0.0 — 30/11/2026

Primeira versão.

- Skill `estimar-horas`: lê a demanda (texto, arquivo ou issue), faz um reconhecimento do código afetado, quebra em tarefas ou mantém uma só, estima em três pontos e entrega tabela, premissas, escopo e riscos.
- `scripts/estimar.py`: PERT por tarefa, faixa esperado / P80 / P90, contingência, fator do perfil e prazo em dias úteis; avisos de teto por tarefa e de incerteza alta; exportação em Markdown (`--md`) e JSON (`--json`); `--salvar` guarda a estimativa para a calibração.
- `references/referencias.md`: faixas por tipo de tarefa e ajustes de contexto. `references/checklist-quebra.md`: regras de quebra e o que costuma ser esquecido.
- `/estimar-horas:setup` e `scripts/config.py`: horas produtivas por dia, perfil ou fator próprio, contingência, percentil, teto por tarefa e tarefas padrão.
- `scripts/registrar.py` e `scripts/calibrar.py`: horas reais por tarefa, comparação com o estimado (geral e por tipo) e fator sugerido.
