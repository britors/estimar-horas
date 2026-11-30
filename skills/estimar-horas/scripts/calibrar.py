#!/usr/bin/env python3
"""Compara as horas reais com as estimadas e sugere o fator de velocidade.

    calibrar.py                 mostra a comparação e o fator sugerido
    calibrar.py --aplicar       grava o fator sugerido na configuração
    calibrar.py --md ARQUIVO    grava o relatório em Markdown

Usa só as tarefas com horas reais (registrar.py). O fator sugerido é a soma das
horas reais dividida pela soma das horas esperadas para o perfil pleno, que é a
base das estimativas: é o fator que teria acertado o total dessas tarefas.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

MINIMO = 5  # tarefas com horas reais para sugerir um fator


def pct(n, d):
    return f"{comum.fmt(100 * n / d, 0)}%" if d else "—"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--aplicar", action="store_true", help="grava o fator sugerido na configuração")
    ap.add_argument("--md", help="grava o relatório neste arquivo Markdown")
    a = ap.parse_args()

    todas = comum.ler_estimativas()
    feitas = [t for e in todas for t in e["tarefas"] if t.get("real") is not None]
    if not feitas:
        sys.exit("Nenhuma tarefa com horas reais. Salve estimativas com estimar.py --salvar e registre as horas com registrar.py.")

    cfg = comum.carregar_config()
    atual = comum.fator(cfg)
    real = sum(t["real"] for t in feitas)
    base = sum(t["esperado_base"] for t in feitas)
    estimado = sum(t["esperado"] for t in feitas)
    sugerido = real / base

    out = ["# Calibração do estimar-horas", "",
           f"- Tarefas com horas reais: {len(feitas)}, de {len(todas)} estimativa(s)",
           f"- Estimado: {comum.fmt_h(estimado)} · real: {comum.fmt_h(real)} · real / estimado: {comum.fmt(real / estimado, 2)}×",
           f"- Reais dentro da faixa otimista–pessimista: "
           f"{pct(sum(1 for t in feitas if t['otimista'] * t['esperado'] / t['esperado_base'] <= t['real'] <= t['pessimista'] * t['esperado'] / t['esperado_base']), len(feitas))}"]

    completas = [e for e in todas if e["tarefas"] and all(t.get("real") is not None for t in e["tarefas"])]
    if completas:
        couberam = sum(1 for e in completas if sum(t["real"] for t in e["tarefas"]) <= e["total"])
        out.append(f"- Estimativas completas que couberam no total com contingência: {couberam} de {len(completas)}")

    tipos = {}
    for t in feitas:
        tipos.setdefault(t.get("tipo") or "sem tipo", []).append(t)
    if len(tipos) > 1 or "sem tipo" not in tipos:
        out += ["", "| Tipo | Tarefas | Estimado | Real | Real / estimado |", "| --- | ---: | ---: | ---: | ---: |"]
        for tipo, ts in sorted(tipos.items()):
            e, r = sum(t["esperado"] for t in ts), sum(t["real"] for t in ts)
            out.append(f"| {tipo} | {len(ts)} | {comum.fmt(e)} | {comum.fmt(r)} | {comum.fmt(r / e, 2)}× |")

    out.append("")
    if len(feitas) < MINIMO:
        out.append(f"Ainda são poucas tarefas para calibrar (mínimo {MINIMO}). Fator atual mantido: {comum.fmt(atual, 2)}×.")
        a.aplicar = False
    else:
        out.append(f"Fator atual: {comum.fmt(atual, 2)}× ({cfg['perfil'] if not cfg.get('fator') else 'manual'}). "
                   f"Fator sugerido: **{comum.fmt(sugerido, 2)}×**.")
        if abs(sugerido - atual) / atual < 0.1:
            out.append("A diferença é menor que 10%: o fator atual está bom.")
        elif not a.aplicar:
            out.append("Para usar o sugerido, rode calibrar.py --aplicar.")
    if any(t.get("tipo") for t in feitas):
        out.append("Se um tipo destoa muito dos outros, ajuste as faixas dele em references/referencias.md em vez do fator geral.")

    texto = "\n".join(out) + "\n"
    print(texto, end="")
    if a.md:
        Path(a.md).write_text(texto, encoding="utf-8")
        print(f"\nRelatório gravado em {a.md}.")
    if a.aplicar:
        cfg["fator"] = round(sugerido, 2)
        comum.salvar_config(cfg)
        print(f"\nFator {comum.fmt(sugerido, 2)}× gravado na configuração. Para voltar ao do perfil: config.py definir fator nenhum.")


if __name__ == "__main__":
    main()
