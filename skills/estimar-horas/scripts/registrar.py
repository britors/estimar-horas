#!/usr/bin/env python3
"""Registra as horas reais das tarefas de uma estimativa salva (estimar.py --salvar).

    registrar.py                          lista as estimativas salvas e o que falta registrar
    registrar.py NUM                      mostra uma estimativa, tarefa a tarefa
    registrar.py NUM TAREFA HORAS [...]   grava as horas reais (repita pares TAREFA HORAS)
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402


def pendentes(est):
    return sum(1 for t in est["tarefas"] if t.get("real") is None)


def listar(todas):
    if not todas:
        print("Nenhuma estimativa salva. Use estimar.py --salvar.")
        return
    print("| Nº | Data | Estimativa | Tarefas | Sem horas reais | Total estimado | Real até agora |")
    print("| ---: | --- | --- | ---: | ---: | ---: | ---: |")
    for e in todas:
        real = sum(t.get("real") or 0 for t in e["tarefas"])
        print(f"| {e['numero']} | {e['data']} | {e['titulo']} | {len(e['tarefas'])} | {pendentes(e)} | "
              f"{comum.fmt_h(e['total'])} | {comum.fmt_h(real)} |")


def mostrar(e):
    print(f"# Estimativa nº {e['numero']}: {e['titulo']} ({e['data']})\n")
    print("| # | Tarefa | Tipo | Esperado | Real |")
    print("| ---: | --- | --- | ---: | ---: |")
    for t in e["tarefas"]:
        real = comum.fmt(t["real"]) if t.get("real") is not None else "—"
        print(f"| {t['n']} | {t['descricao']} | {t.get('tipo') or '—'} | {comum.fmt(t['esperado'])} | {real} |")
    print(f"\nTotal estimado com contingência: {comum.fmt_h(e['total'])}. Sem horas reais: {pendentes(e)} tarefa(s).")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("numero", nargs="?", type=int, help="número da estimativa")
    ap.add_argument("pares", nargs="*", help="TAREFA HORAS [TAREFA HORAS ...]")
    a = ap.parse_args()

    todas = comum.ler_estimativas()
    if a.numero is None:
        listar(todas)
        return
    est = next((e for e in todas if e["numero"] == a.numero), None)
    if est is None:
        sys.exit(f"Estimativa nº {a.numero} não encontrada. Rode registrar.py sem argumentos para ver a lista.")
    if not a.pares:
        mostrar(est)
        return
    if len(a.pares) % 2:
        sys.exit("Use: registrar.py NUM TAREFA HORAS [TAREFA HORAS ...]")

    for tarefa, horas in zip(a.pares[::2], a.pares[1::2]):
        try:
            n, h = int(tarefa), comum.numero(horas)
        except ValueError:
            sys.exit(f'Par inválido: "{tarefa} {horas}". A tarefa é o número dela e as horas, um número.')
        t = next((t for t in est["tarefas"] if t["n"] == n), None)
        if t is None:
            sys.exit(f"A estimativa nº {a.numero} não tem a tarefa {n}.")
        if h <= 0:
            sys.exit("As horas reais precisam ser maiores que zero.")
        antes = t.get("real")
        t["real"] = h
        extra = f" (antes {comum.fmt_h(antes)})" if antes is not None else ""
        print(f"Tarefa {n} ({t['descricao']}): {comum.fmt_h(h)} reais, {comum.fmt_h(t['esperado'])} estimadas{extra}.")
    comum.gravar_estimativas(todas)
    if pendentes(est) == 0:
        print("\nTodas as tarefas desta estimativa têm horas reais. Rode calibrar.py para ver o ajuste sugerido.")


if __name__ == "__main__":
    main()
