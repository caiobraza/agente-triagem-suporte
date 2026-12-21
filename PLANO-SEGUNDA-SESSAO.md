# Segunda sessão — Diagnóstico real

Escolha feita em 20/12/2026: Caio pediu pra Beru escolher entre diagnóstico real e LLM; ficou diagnóstico real primeiro (ping, DNS, disco), LLM depois.

## Objetivo
Adicionar um agente de diagnóstico que roda testes de verdade na máquina e anexa o resultado ao chamado triado, sem chave de API e só com biblioteca padrão.

## Passo a passo (montar junto, Caio revisando)
1. `src/diagnostico.py` com três funções puras e testáveis:
   - `ping(host)` — usa `subprocess` com timeout curto; retorna ok/falha + tempo médio quando der pra extrair.
   - `resolver_dns(nome)` — `socket.getaddrinfo`; retorna IPs ou erro.
   - `espaco_disco(caminho)` — `shutil.disk_usage`; retorna % livre e alerta se < 10%.
2. Cada função retorna um dicionário simples: `{"teste": ..., "ok": bool, "detalhe": "..."}` — nunca levanta exceção pra fora; erro vira `ok=False` com a mensagem.
3. Ligar na triagem: chamado de categoria `rede` roda ping + DNS; `hardware`/`software` roda disco. Mostrar o diagnóstico logo abaixo da justificativa no `src/main.py`.
4. Teste novo em `tests/test_diagnostico.py`: DNS de `localhost` resolve, disco da pasta atual retorna % entre 0 e 100, ping pra host inválido retorna `ok=False` sem travar (timeout curto).
5. Rodar `python -m src.main` e os dois testes no notebook do Caio; conferir saída igual.

## Cuidados
- Timeout em tudo que toca rede (2–3s) pra triagem não travar.
- Comando de ping muda entre Windows (`-n`) e Linux (`-c`): detectar com `platform.system()`.
- Nada de instalar pacote: só biblioteca padrão, igual à v1.

## Depois disso
LLM via Groq/Gemini pra classificar chamado fora das palavras-chave, mantendo o classificador por regras como reserva.
