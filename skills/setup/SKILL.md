---
name: setup
description: Configura os parâmetros das estimativas de horas (horas produtivas por dia, perfil, contingência, teto por tarefa, percentil e tarefas padrão). Use quando o usuário digitar /estimar-horas:setup. Configures the hour estimate parameters.
disable-model-invocation: true
---

# Configurar o estimar-horas

O script fica em `../estimar-horas/scripts/config.py`, a partir da pasta deste SKILL.md. Use o caminho absoluto.

1. Rode `python3 <script>` e mostre ao usuário a configuração atual.
2. Se o usuário já passou valores ao chamar `/estimar-horas:setup` (por exemplo `perfil senior horas_dia 7`), use-os e pule para o passo 4.
3. Senão, pergunte com a ferramenta de perguntas, se houver, em no máximo duas rodadas. Mostre o valor atual de cada parâmetro e marque como recomendado o padrão:
   - **Horas produtivas por dia:** 6 (recomendado), 7 ou 8. São as horas de trabalho efetivo na tarefa, já tirando reuniões e interrupções.
   - **Perfil de quem executa:** júnior (1,5×), pleno (1,0×, recomendado) ou sênior (0,8×). As faixas são estimadas para pleno e o fator ajusta para o perfil.
   - **Contingência por risco:** 10%, 15% (recomendado) ou 25%.
   - **Total usado no prazo:** esperado (recomendado), P80 ou P90. P80 e P90 dão prazos com 80% e 90% de chance de serem cumpridos.
   - **Teto por tarefa:** 4 h, 8 h (recomendado) ou 16 h. Acima dele, a tarefa é quebrada.
   - **Tarefas padrão:** testes, revisão de código, deploy e documentação. Pergunte se alguma sai ou se falta alguma.

   Se o usuário quiser um fator próprio, diferente dos perfis, grave-o em `fator`; para voltar ao fator do perfil, grave `fator nenhum`.
4. Grave tudo numa chamada: `python3 <script> definir CHAVE VALOR [CHAVE VALOR ...]`. As chaves são `horas_dia`, `perfil`, `fator`, `contingencia`, `percentil`, `teto_tarefa` e `tarefas_padrao` (lista separada por vírgula, entre aspas). Mostre o resultado ao usuário.

Para voltar aos padrões, use `python3 <script> resetar`. A configuração vale para as próximas estimativas. Para mudar um parâmetro só numa estimativa, basta pedir: a skill estimar-horas passa a opção ao script.
