<p align="center"><img src="assets/demo.gif" alt="ARA 1066 demo" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="ARA 1066 logo" width="120"></p>

# ARA 1066 — Guía de Transporte Público

**La ruta estimada más rápida por tu propia red — transbordos, espera y tarifa incluidos, solo en tu máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1066/actions/workflows/ci.yml/badge.svg)

## Qué hace

ARA 1066 orienta decisiones prácticas de transporte público sobre una red que **tú** aportas (paradas, líneas, minutos de viaje, tarifa, intervalo). Busca la ruta (Dijkstra sobre estados parada+línea) que minimiza el tiempo total estimado = minutos de viaje + espera esperada (`headway_min / 2` en cada embarque) + penalización por transbordo (5 min por defecto, configurable). La tarifa se cobra una vez por embarque (tarifa fija por línea). Los tramos son bidireccionales salvo `"one_way": true`. Sin ruta, o parada desconocida, es un error claro — nunca un itinerario inventado.

- Planificador origen → destino con botón de invertir, tarjetas de números grandes (tiempo total, tarifa, transbordos, espera) e itinerario paso a paso
- Pega el JSON de tu propia red (`legs` o `lines`+`stops`) y planifica localmente
- Interfaz trilingüe EN (predeterminado) / PT / ES con preferencia guardada
- CLI + API JSON local, demo determinista sin conexión

## Interfaz

![ARA 1066](assets/print.png)

## Gráfico generado por el propio código

![gráfico](assets/grafico.svg)

## Cómo ejecutar

Sin dependencias externas. Python 3, solo biblioteca estándar.

```bash
./bin/ara1066 demo
./bin/ara1066 demo --lang es          # en | pt | es
./bin/ara1066 plan exemplo/rede.json  # origen/destino dentro del JSON
./bin/ara1066 grafico assets/grafico.svg
./bin/ara1066 serve   # http://127.0.0.1:10660
make check
```

## Demo determinista

Red ficticia fija (fecha de referencia 2026-12-17). La ruta con un transbordo vence al autobús directo Amarela (espera 12 + viaje 28 = 40 min):

```text
ARA 1066 — Guía de Transporte Público (demo, 2026-12-17)
Central -> Aeroporto
- Verde: Embarca Central -> Parque (espera 3 min, viaje 15 min, tarifa 4.50)
- Azul: Embarca Parque -> Aeroporto (espera 4 min, viaje 11 min, tarifa 4.00)
total estimado 38 min · 1 transbordo(s) · tarifa 8.50
```

## Ejemplo de entrada

Mira [`exemplo/rede.json`](exemplo/rede.json): `{"stops":[...], "legs":[{"from","to","line","minutes","fare","headway_min"}], "origin":..., "destination":...}` — o `{"lines":[{"name","stops","segment_minutes","fare","headway_min"}]}`.

## API local

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"agente":"ara1066","porta":10660}` |
| GET | `/api/demo` | ruta demo determinista + red |
| POST | `/api/plan` | `{"origin","destination"}` en la red demo, o con tus `legs`/`lines` |

## Pruebas

```bash
make test
make check   # pruebas + diff del gráfico byte a byte + demo + ejemplo
```

## Privacidad

Funciona solo en `127.0.0.1:10660`, sin conexión, sin telemetría, sin CDN y sin nube. Tu red y tus viajes nunca salen de tu máquina. La interfaz es trilingüe (EN predeterminado, PT, ES) con la preferencia guardada en `localStorage`.

## Límites honestos

Estimaciones calculadas **solo con los datos que aportas**: la espera esperada es `intervalo/2`, la penalización por transbordo es fija de 5 minutos y la tarifa es fija por embarque. Los servicios reales se retrasan, cambian de recorrido y de precio. Esto **no** sustituye la información oficial del operador, horarios ni alertas de servicio — consulta siempre con el operador antes de viajar.

## Licencia

MIT © 2026 allyxzs. Mira [LICENSE](LICENSE).
