#!/usr/bin/env python3
"""Estima o esforço em horas de uma lista de tarefas com três pontos (PERT).

Cada tarefa é "descrição|otimista|provável|pessimista[|tipo]", em horas. O tipo
(back, front, bug, apoio...) é opcional e serve para a calibração. Exemplo:

    estimar.py --tarefa "Endpoint de cadastro|2|4|8" --tarefa "Tela|3|5|10" --md estimativa.md

Cada tarefa vale (o + 4p + q) / 6, multiplicado pelo fator do perfil. O total
soma as médias, combina os desvios e aplica o percentil e a contingência da
configuração (config.py). O prazo divide o total pelas horas produtivas por dia.
Com --salvar, a estimativa ganha um número e fica guardada para registrar.py.
"""

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402


def ler_tarefas(itens):
    tarefas = []
    for item in itens:
        partes = [p.strip() for p in item.split("|")]
        if len(partes) == 2:  # tarefa com um ponto só: o = p = q
            partes += [partes[1], partes[1]]
        if len(partes) not in (4, 5) or not partes[0]:
            sys.exit(f'Tarefa inválida: "{item}". Use "descrição|otimista|provável|pessimista[|tipo]".')
        tipo = partes[4].lower() if len(partes) == 5 and partes[4] else None
        try:
            o, p, q = (comum.numero(x) for x in partes[1:4])
        except ValueError:
            sys.exit(f'Tarefa inválida: "{item}". As horas precisam ser números.')
        if not 0 < o <= p <= q:
            sys.exit(f'Tarefa inválida: "{item}". Precisa de 0 < otimista ≤ provável ≤ pessimista.')
        tarefas.append((partes[0], o, p, q, tipo))
    return tarefas


def relatorio(titulo, linhas, t, cfg, f, avisos):
    pct = {"esperado": "esperado", "p80": "P80", "p90": "P90"}[cfg["percentil"]]
    out = [f"# {titulo}", ""]
    out += ["| # | Tarefa | Otimista | Provável | Pessimista | Esperado |",
            "| ---: | --- | ---: | ---: | ---: | ---: |"]
    for i, (desc, o, p, q, m, _) in enumerate(linhas, 1):
        out.append(f"| {i} | {desc} | {comum.fmt(o)} | {comum.fmt(p)} | {comum.fmt(q)} | {comum.fmt(m)} |")
    out.append(f"| | **Soma** | | | | **{comum.fmt(t['media'])}** |")
    out += ["",
            f"- Faixa: esperado {comum.fmt_h(t['media'])} · P80 {comum.fmt_h(t['p80'])} · P90 {comum.fmt_h(t['p90'])}",
            f"- Total com contingência de {comum.fmt(cfg['contingencia'], 0)}% sobre o {pct}: **{comum.fmt_h(t['final'])}**",
            f"- Prazo: **{comum.fmt(t['dias'])} dias úteis** (≈ {math.ceil(t['dias'] - 1e-9)}) a {comum.fmt(cfg['horas_dia'])} h produtivas por dia",
            f"- Perfil: {cfg['perfil']}, fator {comum.fmt(f, 2)}× já aplicado às horas da tabela"]
    if avisos:
        out += ["", "Avisos:"] + [f"- {a}" for a in avisos]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tarefa", action="append", default=[], help='"descrição|otimista|provável|pessimista" (repita)')
    ap.add_argument("--arquivo", help="arquivo com uma tarefa por linha, no mesmo formato")
    ap.add_argument("--titulo", default="Estimativa de esforço", help="título do relatório")
    ap.add_argument("--perfil", help="junior, pleno ou senior (padrão: o da configuração)")
    ap.add_argument("--fator", help="fator de velocidade manual (substitui o do perfil)")
    ap.add_argument("--contingencia", help="contingência em %% (padrão: a da configuração)")
    ap.add_argument("--horas-dia", help="horas produtivas por dia (padrão: a da configuração)")
    ap.add_argument("--percentil", help="esperado, p80 ou p90 (padrão: o da configuração)")
    ap.add_argument("--md", help="grava a estimativa neste arquivo Markdown")
    ap.add_argument("--json", action="store_true", help="imprime o resultado em JSON")
    ap.add_argument("--salvar", action="store_true", help="guarda a estimativa para registrar as horas reais depois")
    a = ap.parse_args()

    cfg = comum.carregar_config()
    for chave, valor in (("perfil", a.perfil), ("fator", a.fator), ("contingencia", a.contingencia),
                         ("horas_dia", a.horas_dia), ("percentil", a.percentil)):
        if valor is not None:
            try:
                cfg[chave] = comum.converter(chave, valor)
            except ValueError as e:
                sys.exit(str(e))
    if a.perfil and a.fator is None:
        cfg["fator"] = None

    itens = list(a.tarefa)
    if a.arquivo:
        itens += [l for l in Path(a.arquivo).read_text(encoding="utf-8").splitlines()
                  if l.strip() and not l.lstrip().startswith("#")]
    tarefas = ler_tarefas(itens)
    if not tarefas:
        sys.exit("Nenhuma tarefa. Use --tarefa ou --arquivo.")

    f = comum.fator(cfg)
    linhas, avisos = [], []
    for desc, o, p, q, _ in tarefas:
        m, d = comum.pert(o, p, q)
        linhas.append((desc, o * f, p * f, q * f, m * f, d * f))
        if p * f > cfg["teto_tarefa"]:
            avisos.append(f'"{desc}" passa do teto de {comum.fmt_h(cfg["teto_tarefa"])} por tarefa: quebre-a em partes menores.')
        if q >= 3 * p:
            avisos.append(f'"{desc}" tem pessimista ≥ 3× o provável: incerteza alta, vale investigar antes (spike).')
    t = comum.total([(m, d) for *_, m, d in linhas], cfg)
    num = None
    if a.salvar:
        num = comum.salvar_estimativa({
            "titulo": a.titulo, "perfil": cfg["perfil"], "fator": f, "contingencia": cfg["contingencia"],
            "total": round(t["final"], 2),
            "tarefas": [{"n": i, "descricao": desc, "tipo": tipo, "otimista": o, "provavel": p, "pessimista": q,
                         "esperado_base": round(comum.pert(o, p, q)[0], 3), "esperado": round(l[4], 3)}
                        for i, ((desc, o, p, q, tipo), l) in enumerate(zip(tarefas, linhas), 1)]})

    if a.json:
        print(json.dumps({"numero": num, "titulo": a.titulo, "fator": f, "config": cfg, "avisos": avisos,
                          "tarefas": [dict(zip(("descricao", "otimista", "provavel", "pessimista", "esperado", "desvio"), l))
                                      for l in linhas],
                          "total": t}, ensure_ascii=False, indent=2))
        for av in avisos:
            print(f"Aviso: {av}", file=sys.stderr)
    else:
        texto = relatorio(a.titulo, linhas, t, cfg, f, avisos)
        if num:
            texto += (f"\nEstimativa salva como nº {num}. Ao terminar cada tarefa, registre as horas reais com "
                      f"`registrar.py {num} <tarefa> <horas>`.\n")
        print(texto, end="")
        if a.md:
            Path(a.md).write_text(texto, encoding="utf-8")
            print(f"\nEstimativa gravada em {a.md}.")


if __name__ == "__main__":
    main()
