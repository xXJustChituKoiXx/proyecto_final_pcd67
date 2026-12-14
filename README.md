# ¿Ganar más carreras significa ganar más dinero?
### Análisis de las carreras de caballos de Hong Kong (temporadas 2014–2017)

Proyecto final de Ciencia de Datos. Analizamos **30 189 participaciones** (caballo-carrera) en **2 367 carreras** de los hipódromos de Sha Tin y Happy Valley para responder una pregunta concreta: **¿los jinetes, entrenadores y caballos que más ganan son también los más rentables para apostar?**

La presentación completa está en **[`presentacion.ipynb`](presentacion.ipynb)**: explica el dataset, la limpieza, la exploración y los tres hallazgos, con todas las gráficas. También hay un reporte ejecutivo en [`resultados/reporte_final.html`](resultados/reporte_final.html).

---

## Preguntas de investigación

| # | Pregunta |
|---|----------|
| P1 | ¿Los jinetes y entrenadores con mayor tasa de victoria son también los más rentables? |
| P2 | ¿El estado de la pista cambia la forma en que se ganan las carreras? |
| P3 | ¿Conviene apostar a favoritos (cuota baja) o a outsiders (cuota alta)? |

**Métrica principal:** el *retorno plano*. Es lo que se recupera, en promedio, apostando 1 unidad a cada participación: se recibe la cuota si el caballo gana y 0 si pierde. **1.0 es el punto de equilibrio.**

## Hallazgos principales

1. **Efectividad ≠ rentabilidad.** El jinete más ganador (J Moreira, 24.7 % de victorias) devuelve solo **0.858** por unidad apostada, porque el mercado baja su cuota (5.07 en promedio). Los jinetes que superan 1.0 tienen pocas montas y dependen de una o dos sorpresas: su intervalo de confianza al 95 % (bootstrap) incluye pérdidas. Ningún entrenador supera 1.0.
2. **La distancia, más que la pista, decide cómo se gana.** En carreras de 1000–1200 m ~60 % de los ganadores van adelante desde el inicio; de 1400 a 2200 m lo más común es ganar remontando. A igual distancia, las condiciones de pista se comportan de forma muy parecida.
3. **Los outsiders son la peor apuesta.** Ningún rango de cuota supera 1.0. Las cuotas de 50+ devuelven **0.451**, frente a 0.81–0.86 de los favoritos. Esto se debe al *sesgo favorito–outsider*: los caballos con cuota ≈ 88 ganan solo el 45 % de las veces que su cuota promete.

**Contexto clave:** en cada carrera las probabilidades implícitas suman ≈ 123 %. Eso significa que el mercado se queda con ≈ 19 % de lo apostado, y por eso apostar sin criterio devuelve 0.733.

## Datos

Fuente: *Hong Kong Horse Racing Results 2014-17 Seasons* (Kaggle), con los resultados oficiales del Hong Kong Jockey Club.

| Archivo | Contenido |
|---|---|
| `datos/race-result-horse.csv` | 1 fila por caballo en cada carrera: jinete, entrenador, pesos, cajón, posiciones por tramo, tiempo y cuota |
| `datos/race-result-race.csv` | 1 fila por carrera: fecha, hipódromo, distancia, clase, condición de pista y tiempos parciales |
| `datos/carreras_limpio.csv` | Las dos tablas unidas por `race_id`, limpias y con variables nuevas (generado por el pipeline) |

## Estructura del repositorio

```
proyecto_final_pcd67/
├── presentacion.ipynb       Presentación del proyecto (notebook)
├── requirements.txt         Dependencias con versiones fijas
├── datos/                   Datos crudos y datos limpios
├── src/
│   ├── main.py              Ejecuta el pipeline completo en orden
│   ├── exploracion.py       1. Diagnóstico de calidad  → resultados/exploracion_inicial.json
│   ├── limpieza.py          2. Limpieza y nuevas variables → datos/carreras_limpio.csv
│   ├── estadisticas.py      3. Tablas de cada hallazgo → resultados/h*.csv
│   ├── visualizer.py        4. Figuras → resultados/fig*.png
│   └── resumen.py           5. Reporte ejecutivo → resultados/reporte_final.html
└── resultados/              Tablas, figuras y reporte generados
```

## Cómo ejecutarlo

Se necesita **Python 3.12 o superior** (se probó con Python 3.14).

```bash
# 1. Crear y activar un entorno virtual
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # Linux / macOS

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Regenerar todo el pipeline (datos limpios, tablas, figuras y reporte HTML)
cd src
python main.py
```

El pipeline usa rutas relativas a `src/`, así que `main.py` debe ejecutarse **desde esa carpeta**.

Para ver la presentación, abre `presentacion.ipynb` desde la raíz del repositorio en VS Code o Jupyter y ejecuta todas las celdas. El notebook lee los archivos de `datos/` y `resultados/`. Para regenerar los datos limpios desde el propio notebook, cambia `EJECUTAR_PIPELINE = True` en la sección 5.

## Limitaciones

- Solo cubre tres temporadas de un mercado (Hong Kong).
- Las cuotas son las finales; no sabemos cómo cambiaron antes de la carrera.
- El tipo de trayectoria se define con la posición final, así que describe la carrera pero no la predice.
- Los tiempos parciales son los del caballo que iba en punta, no los de cada caballo.
- Algunas condiciones de pista (SOFT, YIELDING TO SOFT) tienen una sola carrera.
