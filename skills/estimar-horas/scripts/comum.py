"""Funções compartilhadas pelos scripts do estimar-horas: configuração, PERT e formatação."""

import json
import math
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

PASTA = Path.home() / ".claude" / "estimar-horas"
ARQ_CONFIG = PASTA / "config.json"
ARQ_ESTIMATIVAS = PASTA / "estimativas.jsonl"

PERFIS = {"junior": 1.5, "pleno": 1.0, "senior": 0.8}
PERCENTIS = {"esperado": 0.0, "p80": 0.8416, "p90": 1.2816}  # z da normal

PADROES = {
    "horas_dia": 6.0,
    "perfil": "pleno",
    "fator": None,  # se definido, substitui o fator do perfil
    "contingencia": 15.0,
    "teto_tarefa": 8.0,
    "percentil": "esperado",
    "tarefas_padrao": ["testes", "revisão de código", "deploy", "documentação"],
}

DESCRICOES = {
    "horas_dia": "horas produtivas por dia",
    "perfil": "perfil de quem executa (junior, pleno, senior)",
    "fator": "fator de velocidade manual; vazio usa o do perfil",
    "contingencia": "contingência por risco, em %",
    "teto_tarefa": "horas máximas por tarefa antes de quebrar",
    "percentil": "total usado no prazo (esperado, p80, p90)",
    "tarefas_padrao": "tarefas que entram sempre, separadas por vírgula",
}


def carregar_config():
    cfg = dict(PADROES)
    if ARQ_CONFIG.exists():
        try:
            cfg.update(json.loads(ARQ_CONFIG.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
    return cfg


def salvar_config(cfg):
    PASTA.mkdir(parents=True, exist_ok=True)
    ARQ_CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def converter(chave, valor):
    """Converte o texto digitado no tipo da chave; levanta ValueError se inválido."""
    if chave not in PADROES:
        raise ValueError(f'Chave desconhecida: "{chave}". Use uma de: {", ".join(PADROES)}.')
    v = valor.strip()
    if chave in ("horas_dia", "contingencia", "teto_tarefa", "fator"):
        if chave == "fator" and v in ("", "-", "nenhum"):
            return None
        n = numero(v)
        if n < 0 or (chave != "contingencia" and n == 0):
            raise ValueError(f"{chave} precisa ser maior que zero.")
        if chave == "horas_dia" and n > 24:
            raise ValueError("horas_dia não pode passar de 24.")
        return n
    if chave == "perfil":
        v = v.lower().replace("ê", "e").replace("ú", "u")
        if v not in PERFIS:
            raise ValueError(f"perfil precisa ser um de: {', '.join(PERFIS)}.")
        return v
    if chave == "percentil":
        v = v.lower()
        if v not in PERCENTIS:
            raise ValueError(f"percentil precisa ser um de: {', '.join(PERCENTIS)}.")
        return v
    return [t.strip() for t in v.split(",") if t.strip()]


def fator(cfg):
    return cfg["fator"] if cfg.get("fator") else PERFIS[cfg["perfil"]]


def numero(texto):
    try:
        return float(str(texto).strip().replace(",", "."))
    except ValueError:
        raise ValueError(f'"{texto}" não é um número.') from None


def pert(o, p, q):
    """Média e desvio-padrão PERT de uma tarefa com três pontos."""
    return (o + 4 * p + q) / 6, (q - o) / 6


def total(tarefas_pert, cfg):
    """Soma as tarefas (média, desvio) e aplica percentil e contingência."""
    media = sum(m for m, _ in tarefas_pert)
    desvio = math.sqrt(sum(d * d for _, d in tarefas_pert))
    base = media + PERCENTIS[cfg["percentil"]] * desvio
    final = base * (1 + cfg["contingencia"] / 100)
    return {"media": media, "desvio": desvio, "base": base, "final": final,
            "p80": media + PERCENTIS["p80"] * desvio, "p90": media + PERCENTIS["p90"] * desvio,
            "dias": final / cfg["horas_dia"]}


def fmt(n, casas=1):
    q = Decimal(str(n)).quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)
    return f"{q:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_h(n):
    return f"{fmt(n)} h"


def ler_estimativas():
    if not ARQ_ESTIMATIVAS.exists():
        return []
    out = []
    for linha in ARQ_ESTIMATIVAS.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(linha))
        except ValueError:
            pass
    return out


def gravar_estimativas(estimativas):
    PASTA.mkdir(parents=True, exist_ok=True)
    ARQ_ESTIMATIVAS.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in estimativas), encoding="utf-8")


def salvar_estimativa(est):
    """Acrescenta a estimativa com o próximo número e a data de hoje; devolve o número."""
    todas = ler_estimativas()
    est = {"numero": max((e["numero"] for e in todas), default=0) + 1,
           "data": date.today().isoformat(), **est}
    todas.append(est)
    gravar_estimativas(todas)
    return est["numero"]
