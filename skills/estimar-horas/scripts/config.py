#!/usr/bin/env python3
"""Mostra e altera a configuração do estimar-horas (~/.claude/estimar-horas/config.json).

    config.py                      mostra a configuração atual
    config.py definir CHAVE VALOR  altera uma chave (repita pares para várias)
    config.py resetar              volta aos padrões
    config.py --json               mostra em JSON
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402


def mostrar(cfg):
    origem = "gravada" if comum.ARQ_CONFIG.exists() else "padrão, nada gravado ainda"
    print(f"Configuração do estimar-horas ({origem}):\n")
    for chave, desc in comum.DESCRICOES.items():
        v = cfg[chave]
        if chave == "fator":
            v = comum.fmt(v, 2) if v else f"do perfil ({comum.fmt(comum.PERFIS[cfg['perfil']], 2)}×)"
        elif isinstance(v, list):
            v = ", ".join(v) or "nenhuma"
        elif isinstance(v, float):
            v = comum.fmt(v)
        print(f"- {chave}: {v} — {desc}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("comando", nargs="?", default="mostrar", choices=["mostrar", "definir", "resetar"])
    ap.add_argument("pares", nargs="*", help="CHAVE VALOR [CHAVE VALOR ...]")
    ap.add_argument("--json", action="store_true", help="mostra a configuração em JSON")
    a = ap.parse_args()

    cfg = comum.carregar_config()
    if a.comando == "resetar":
        comum.salvar_config(dict(comum.PADROES))
        cfg = comum.carregar_config()
        print("Configuração voltou aos padrões.\n")
    elif a.comando == "definir":
        if not a.pares or len(a.pares) % 2:
            sys.exit("Use: config.py definir CHAVE VALOR [CHAVE VALOR ...]")
        for chave, valor in zip(a.pares[::2], a.pares[1::2]):
            try:
                cfg[chave] = comum.converter(chave, valor)
            except ValueError as e:
                sys.exit(str(e))
        comum.salvar_config(cfg)
        print("Configuração gravada.\n")

    if a.json:
        print(json.dumps(cfg, ensure_ascii=False, indent=2))
    else:
        mostrar(cfg)


if __name__ == "__main__":
    main()
