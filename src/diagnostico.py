# -*- coding: utf-8 -*-
"""Agente de diagnóstico — testes reais na máquina.

Três testes, só biblioteca padrão, nenhum levanta exceção pra fora:
erro vira {"ok": False, "detalhe": "..."}. Timeout curto em tudo que
toca rede, pra triagem nunca travar.
"""
import platform
import re
import shutil
import socket
import subprocess


def ping(host: str = "8.8.8.8", tentativas: int = 2, timeout_s: int = 3) -> dict:
    """Testa conectividade básica com um host (padrão: DNS do Google)."""
    flag = "-n" if platform.system() == "Windows" else "-c"
    comando = ["ping", flag, str(tentativas), host]
    try:
        resultado = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",  # saída do ping no Windows vem em cp850
            timeout=timeout_s + tentativas,
        )
    except (subprocess.TimeoutExpired, OSError) as erro:
        return {"teste": f"ping {host}", "ok": False, "detalhe": f"sem resposta ({erro.__class__.__name__})"}

    saida = resultado.stdout or ""
    if resultado.returncode != 0:
        return {"teste": f"ping {host}", "ok": False, "detalhe": "host não respondeu"}

    # Tempo médio: "Average = 12ms" (Windows) ou "rtt min/avg/max = 1/2/3 ms" (Linux)
    media = re.search(r"(?:Average|Média)\s*=\s*(\d+)\s*ms", saida) or re.search(
        r"=\s*[\d.]+/([\d.]+)/", saida
    )
    detalhe = f"respondeu, tempo médio {media.group(1)} ms" if media else "respondeu"
    return {"teste": f"ping {host}", "ok": True, "detalhe": detalhe}


def resolver_dns(nome: str = "www.google.com") -> dict:
    """Testa resolução de nomes: o DNS está traduzindo nome em IP?"""
    try:
        infos = socket.getaddrinfo(nome, 443, proto=socket.IPPROTO_TCP)
    except socket.gaierror as erro:
        return {"teste": f"dns {nome}", "ok": False, "detalhe": f"não resolveu ({erro})"}
    ips = sorted({info[4][0] for info in infos})
    return {"teste": f"dns {nome}", "ok": True, "detalhe": f"resolveu para {', '.join(ips[:3])}"}


def espaco_disco(caminho: str = ".") -> dict:
    """Espaço livre em disco; alerta se abaixo de 10% (causa clássica de lentidão)."""
    try:
        uso = shutil.disk_usage(caminho)
    except OSError as erro:
        return {"teste": "disco", "ok": False, "detalhe": f"não foi possível ler ({erro})"}
    livre_pct = uso.free / uso.total * 100
    livre_gb = uso.free / (1024 ** 3)
    ok = livre_pct >= 10
    detalhe = f"{livre_gb:.1f} GB livres ({livre_pct:.0f}%)"
    if not ok:
        detalhe += " — abaixo de 10%, provável causa de lentidão"
    return {"teste": "disco", "ok": ok, "detalhe": detalhe}


def diagnosticar(categoria: str) -> list[dict]:
    """Escolhe os testes conforme a categoria do chamado triado."""
    if categoria == "rede":
        return [ping(), resolver_dns()]
    if categoria in ("hardware", "software"):
        return [espaco_disco()]
    return []  # acesso: diagnóstico é no servidor de contas, não na máquina
