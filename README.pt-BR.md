<p align="center"><img src="assets/demo.gif" alt="ARA 1066 demo" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="ARA 1066 logo" width="120"></p>

# ARA 1066 — Guia de Transporte Público

**A rota estimada mais rápida pela sua própria rede — baldeações, espera e tarifa incluídas, só na sua máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1066/actions/workflows/ci.yml/badge.svg)

## O que faz

O ARA 1066 orienta decisões práticas de transporte público sobre uma rede que **você** informa (paradas, linhas, minutos de viagem, tarifa, intervalo). Ele busca a rota (Dijkstra sobre estados parada+linha) que minimiza o tempo total estimado = minutos de viagem + espera esperada (`headway_min / 2` a cada embarque) + penalidade de baldeação (5 min por padrão, configurável). A tarifa é cobrada uma vez por embarque (tarifa fixa por linha). Os trechos são bidirecionais, salvo `"one_way": true`. Sem rota, ou parada desconhecida, é erro claro — nunca um itinerário inventado.

- Planejador origem → destino com botão de inverter, cartões de números grandes (tempo total, tarifa, baldeações, espera) e itinerário passo a passo
- Cole o JSON da sua própria rede (`legs` ou `lines`+`stops`) e planeje localmente
- Interface trilíngue EN (padrão) / PT / ES com preferência salva
- CLI + API JSON local, demo determinística offline

## Interface

![ARA 1066](assets/print.png)

## Gráfico gerado pelo próprio código

![gráfico](assets/grafico.svg)

## Como rodar

Sem dependências externas. Python 3, só biblioteca padrão.

```bash
./bin/ara1066 demo
./bin/ara1066 demo --lang pt          # en | pt | es
./bin/ara1066 plan exemplo/rede.json  # origem/destino dentro do JSON
./bin/ara1066 grafico assets/grafico.svg
./bin/ara1066 serve   # http://127.0.0.1:10660
make check
```

## Demo determinística

Rede fictícia fixa (data de referência 2026-12-17). A rota com uma baldeação vence o ônibus direto Amarela (espera 12 + viagem 28 = 40 min):

```text
ARA 1066 — Guia de Transporte Público (demo, 2026-12-17)
Central -> Aeroporto
- Verde: Embarque Central -> Parque (espera 3 min, viagem 15 min, tarifa 4.50)
- Azul: Embarque Parque -> Aeroporto (espera 4 min, viagem 11 min, tarifa 4.00)
total estimado 38 min · 1 baldeação(ões) · tarifa 8.50
```

## Exemplo de entrada

Veja [`exemplo/rede.json`](exemplo/rede.json): `{"stops":[...], "legs":[{"from","to","line","minutes","fare","headway_min"}], "origin":..., "destination":...}` — ou `{"lines":[{"name","stops","segment_minutes","fare","headway_min"}]}`.

## API local

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"agente":"ara1066","porta":10660}` |
| GET | `/api/demo` | rota demo determinística + rede |
| POST | `/api/plan` | `{"origin","destination"}` na rede demo, ou com seus `legs`/`lines` |

## Testes

```bash
make test
make check   # testes + diff do gráfico byte a byte + demo + exemplo
```

## Privacidade

Roda só em `127.0.0.1:10660`, offline, sem telemetria, sem CDN e sem nuvem. Sua rede e suas viagens nunca saem da sua máquina. A interface é trilíngue (EN padrão, PT, ES) com a preferência salva em `localStorage`.

## Limites honestos

Estimativas calculadas **só a partir dos dados que você fornece**: a espera esperada é `intervalo/2`, a penalidade de baldeação é fixa em 5 minutos e a tarifa é fixa por embarque. Serviços reais atrasam, mudam de trajeto e de preço. Isso **não** substitui a informação oficial da operadora, horários nem alertas de serviço — confira sempre com a operadora antes de viajar.

## Licença

MIT © 2026 allyxzs. Veja [LICENSE](LICENSE).
