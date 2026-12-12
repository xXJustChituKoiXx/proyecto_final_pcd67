import pandas as pd


def _tabla_html(df, max_filas=10):
    if df is None or df.empty:
        return "<p>Sin datos disponibles.</p>"
    sub = df.head(max_filas).copy()
    return sub.to_html(index=False, border=0, classes="tabla-datos")


def generar_reporte():
    h1_j = pd.read_csv("../resultados/h1_jinetes.csv")
    h1_t = pd.read_csv("../resultados/h1_entrenadores.csv")
    h2_p = pd.read_csv("../resultados/h2_condicion_pista.csv")
    h2_pt = pd.read_csv("../resultados/h2_pista_trayectoria.csv")
    h3_c = pd.read_csv("../resultados/h3_rangos_cuota.csv")
    df_limpio = pd.read_csv("../datos/carreras_limpio.csv")

    total_filas = len(df_limpio)
    total_carreras = int(df_limpio["race_id"].nunique()) if "race_id" in df_limpio.columns else 0

    top_j = h1_j.iloc[0]
    lider_wr_j = h1_j.sort_values("win_rate_pct", ascending=False).iloc[0]
    top_t = h1_t.iloc[0]
    lider_wr_t = h1_t.sort_values("win_rate_pct", ascending=False).iloc[0]

    pista_top = h2_p.iloc[0]
    fav_row = h3_c.iloc[0]
    mejor_cuota_row = h3_c.sort_values("retorno_plano_prom", ascending=False).iloc[0]
    outsider_row = h3_c.iloc[-1]

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>Reporte de Analisis de Datos - Carreras de Caballos</title>
<style>
    body {{
        font-family: "Segoe UI", Arial, sans-serif;
        color: #1f2937;
        background-color: #f3f4f6;
        margin: 0;
        padding: 24px;
        line-height: 1.6;
    }}
    .contenedor {{
        max-width: 1080px;
        margin: 0 auto;
        background: #ffffff;
        padding: 36px 44px;
        border-radius: 10px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
    }}
    header {{
        border-bottom: 3px solid #1e3a8a;
        padding-bottom: 16px;
        margin-bottom: 28px;
    }}
    h1 {{
        margin: 0 0 6px 0;
        color: #1e3a8a;
        font-size: 26px;
    }}
    .subtitulo {{
        color: #4b5563;
        font-size: 14px;
        margin: 0;
    }}
    .kpis {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 14px;
        margin-bottom: 30px;
    }}
    .kpi-card {{
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #2563eb;
        border-radius: 6px;
        padding: 14px 16px;
    }}
    .kpi-titulo {{
        font-size: 12px;
        text-transform: uppercase;
        color: #64748b;
        margin-bottom: 4px;
    }}
    .kpi-valor {{
        font-size: 20px;
        font-weight: 700;
        color: #0f172a;
    }}
    h2 {{
        color: #1e3a8a;
        border-bottom: 1px solid #e5e7eb;
        padding-bottom: 6px;
        margin-top: 34px;
        font-size: 20px;
    }}
    .bloque-hallazgo {{
        background: #f9fafb;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 18px 22px;
        margin-bottom: 20px;
    }}
    .bloque-hallazgo p {{
        margin: 8px 0;
    }}
    .etiqueta {{
        font-weight: 700;
        color: #111827;
    }}
    .galeria {{
        display: grid;
        grid-template-columns: 1fr;
        gap: 18px;
        margin: 18px 0;
    }}
    .figura {{
        text-align: center;
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 12px;
    }}
    .figura img {{
        max-width: 100%;
        height: auto;
        border-radius: 4px;
    }}
    .pie-figura {{
        font-size: 12.5px;
        color: #4b5563;
        margin-top: 8px;
    }}
    table.tabla-datos {{
        width: 100%;
        border-collapse: collapse;
        margin: 14px 0 24px 0;
        font-size: 13px;
    }}
    table.tabla-datos th {{
        background-color: #1e3a8a;
        color: #ffffff;
        text-align: left;
        padding: 9px 10px;
    }}
    table.tabla-datos td {{
        padding: 8px 10px;
        border-bottom: 1px solid #e5e7eb;
    }}
    table.tabla-datos tr:nth-child(even) {{
        background-color: #f8fafc;
    }}
    .cierre {{
        background: #eff6ff;
        border-left: 4px solid #1d4ed8;
        padding: 16px 20px;
        border-radius: 6px;
        margin-top: 28px;
    }}
    @media print {{
        body {{ background: #ffffff; padding: 0; }}
        .contenedor {{ box-shadow: none; padding: 0; }}
    }}
</style>
</head>
<body>
<div class="contenedor">
    <header>
        <h1>Analisis de Rendimiento y Eficiencia de Mercado en Carreras de Caballos</h1>
        <p class="subtitulo">Proyecto de Ciencia de Datos | Pipeline Modular de Exploracion, Limpieza, Estadistica y Visualizacion</p>
    </header>

    <div class="kpis">
        <div class="kpi-card">
            <div class="kpi-titulo">Registros Procesados</div>
            <div class="kpi-valor">{total_filas:,}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-titulo">Carreras Unicas</div>
            <div class="kpi-valor">{total_carreras:,}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-titulo">Punto de Equilibrio</div>
            <div class="kpi-valor">1.000</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-titulo">Filtro Minimo H1</div>
            <div class="kpi-valor">&gt;= 100 entradas</div>
        </div>
    </div>

    <h2>1. Introduccion y Metodologia</h2>
    <p>
        Este estudio evalua la relacion entre efectividad deportiva (tasa de victoria o <em>win rate</em>) y rentabilidad financiera
        (retorno plano promedio por unidad apostada a ganador, donde <strong>1.0</strong> representa el punto de equilibrio).
        El flujo de trabajo separa la exploracion inicial, la limpieza de tiempos parciales y cuotas, el calculo de agregaciones
        con control de tamano de muestra y la generacion de graficas diagnosticas.
    </p>
    <div class="figura">
        <img src="fig6_heatmap_correlaciones.png" alt="Matriz de correlacion">
        <div class="pie-figura">Figura 0. Matriz de correlacion lineal entre cuotas, probabilidad implicita, posicion final y variables de ritmo.</div>
    </div>

    <h2>2. Hallazgo 1: Efectividad frente a Retorno Plano en Jinetes y Entrenadores</h2>
    <div class="bloque-hallazgo">
        <p><span class="etiqueta">Problema:</span> Suele asumirse que los jinetes o entrenadores con mayor tasa de victoria son tambien los mas rentables, sin considerar como el volumen de apuestas comprime las cuotas ni el tamano minimo de muestra necesario.</p>
        <p><span class="etiqueta">Analisis:</span> Con al menos 100 entradas, el jinete con mayor retorno plano promedio es <strong>{top_j['jockey']}</strong> ({top_j['retorno_plano_prom']:.3f}, win rate de {top_j['win_rate_pct']:.2f}% en {int(top_j['entradas'])} montas), mientras que el lider en tasa de victoria es <strong>{lider_wr_j['jockey']}</strong> ({lider_wr_j['win_rate_pct']:.2f}% en {int(lider_wr_j['entradas'])} montas), cuyo retorno plano queda en {lider_wr_j['retorno_plano_prom']:.3f} debido a cuotas mas bajas ({lider_wr_j['cuota_promedio']:.2f} promedio). En entrenadores, ninguno supera 1.0: <strong>{top_t['trainer']}</strong> encabeza el retorno plano ({top_t['retorno_plano_prom']:.3f}) y <strong>{lider_wr_t['trainer']}</strong> lidera el win rate ({lider_wr_t['win_rate_pct']:.2f}%, retorno de {lider_wr_t['retorno_plano_prom']:.3f}).</p>
        <p><span class="etiqueta">Conclusion:</span> Una alta frecuencia de victoria no garantiza retorno plano superior a 1.0; la concentracion de apuestas sobre figuras consolidadas reduce el pago por victoria.</p>
        <p><span class="etiqueta">Recomendacion:</span> Exigir un minimo de 100 entradas y evaluar siempre el retorno plano y la cuota promedio junto al win rate antes de seleccionar apuestas.</p>
    </div>

    <div class="galeria">
        <div class="figura">
            <img src="fig1_jinetes_retorno_efectividad.png" alt="Top 8 Jinetes">
            <div class="pie-figura">Figura 1A. Top 8 jinetes (&gt;= 100 montas) ordenados por retorno plano promedio frente a su tasa de victoria.</div>
        </div>
        <div class="figura">
            <img src="fig1b_cuadrante_jinetes.png" alt="Cuadrante Jinetes">
            <div class="pie-figura">Figura 1B. Cuadrante efectividad (%) vs. retorno plano promedio en jinetes (&gt;= 100 entradas).</div>
        </div>
        <div class="figura">
            <img src="fig2_entrenadores_retorno_efectividad.png" alt="Top 8 Entrenadores">
            <div class="pie-figura">Figura 2. Top 8 entrenadores (&gt;= 100 entradas) por retorno plano promedio y tasa de victoria.</div>
        </div>
    </div>

    <h3>Top 8 Jinetes (&gt;= 100 entradas)</h3>
    {_tabla_html(h1_j, max_filas=8)}

    <h3>Top 8 Entrenadores (&gt;= 100 entradas)</h3>
    {_tabla_html(h1_t, max_filas=8)}

    <h2>3. Hallazgo 2: Condicion de Pista, Dinamica de Remate y Trayectoria</h2>
    <div class="bloque-hallazgo">
        <p><span class="etiqueta">Problema:</span> El estado de la superficie modifica la traccion y el desgaste en carrera, por lo que comparar estilos de trayectoria sin controlar la condicion de pista y el conteo de registros (n) puede distorsionar las conclusiones.</p>
        <p><span class="etiqueta">Analisis:</span> La pista con mayor volumen es <strong>{pista_top['track_condition']}</strong> ({int(pista_top['entradas']):,} entradas, retorno plano de {pista_top['retorno_plano_prom']:.3f}). En superficies firmes con muestra amplia (GOOD, GOOD TO FIRM, GOOD TO YIELDING) predomina el perfil consistente arriba, mientras que en pistas humedas o cediendo con muestra moderada (YIELDING, WET SLOW, WET FAST) destaca el caballo sigiloso con cierres mas fuertes. En contraste, categorias como SOFT o YIELDING TO SOFT tienen apenas 12 entradas totales y celdas con n = 0, 1 o 2.</p>
        <p><span class="etiqueta">Conclusion:</span> La ventaja relativa entre correr en punta y rematar desde atras cambia segun el estado de la pista, aunque ninguna condicion alcanza por si sola un retorno plano promedio mayor a 1.0.</p>
        <p><span class="etiqueta">Recomendacion:</span> Apoyarse en el cruce pista-trayectoria solo en condiciones con respaldo muestral suficiente y descartar generalizaciones en estados con conteos minimos.</p>
    </div>

    <div class="galeria">
        <div class="figura">
            <img src="fig3_pista_remate_retorno.png" alt="Pista y Remate">
            <div class="pie-figura">Figura 3. Diferencial de ritmo (ultimo parcial menos primer parcial) y retorno plano por condicion de pista.</div>
        </div>
        <div class="figura">
            <img src="fig4_heatmap_pista_trayectoria.png" alt="Heatmap Pista Trayectoria">
            <div class="pie-figura">Figura 4. Tasa de victoria (%) y conteo de registros (n) por condicion de pista y tipo de trayectoria.</div>
        </div>
    </div>

    <h3>Resumen por Condicion de Pista</h3>
    {_tabla_html(h2_p, max_filas=12)}

    <h2>4. Hallazgo 3: Rangos de Cuota (win_odds) y Saturacion en Favoritos</h2>
    <div class="bloque-hallazgo">
        <p><span class="etiqueta">Problema:</span> En apuestas existe un dilema entre respaldar favoritos de alta probabilidad aparente pero cuotas bajas, o buscar cuotas largas de alto pago nominal pero muy baja frecuencia de acierto.</p>
        <p><span class="etiqueta">Analisis:</span> Los favoritos (<strong>{fav_row['rango_cuota']}</strong>) lideran la tasa de victoria con <strong>{fav_row['win_rate_pct']:.2f}%</strong>, pero su retorno plano promedio es de <strong>{fav_row['retorno_plano_prom']:.3f}</strong> por la saturacion del mercado. El tramo con mejor retorno relativo es <strong>{mejor_cuota_row['rango_cuota']}</strong> ({mejor_cuota_row['retorno_plano_prom']:.3f} con {mejor_cuota_row['win_rate_pct']:.2f}% de win rate), mientras que las cuotas extremas <strong>{outsider_row['rango_cuota']}</strong> caen a {outsider_row['win_rate_pct']:.2f}% de victorias y {outsider_row['retorno_plano_prom']:.3f} de retorno plano.</p>
        <p><span class="etiqueta">Conclusion:</span> Ningun rango de cuota supera 1.0 de forma agregada: los favoritos ganan mas pero tienen cuotas comprimidas, y los outsiders extremos erosionan fuertemente el capital.</p>
        <p><span class="etiqueta">Recomendacion:</span> Evitar apuestas sistematicas en cuotas extremas (50.0+) y no asumir valor automatico en favoritos (&lt;= 2.5); filtrar dentro de rangos intermedios combinando perfil de jinete y estado de pista.</p>
    </div>

    <div class="figura">
        <img src="fig5_rangos_cuota_efectividad_retorno.png" alt="Rangos de cuota">
        <div class="pie-figura">Figura 5. Tasa de victoria (%) y retorno plano promedio por rango de cuota frente al equilibrio (1.0).</div>
    </div>

    <h3>Desglose por Rango de Cuota</h3>
    {_tabla_html(h3_c, max_filas=10)}

    <div class="cierre">
        <strong>Conclusion General:</strong> Efectividad deportiva y rentabilidad financiera no son equivalentes. El mercado ajusta rapidamente las cuotas ante senales evidentes, por lo que el valor analitico surge de combinar control de muestra, relacion cuota-efectividad del jinete y adaptacion de trayectoria a la condicion de pista.
    </div>
</div>
</body>
</html>
"""

    ruta_html = "../resultados/reporte_final.html"
    with open(ruta_html, "w", encoding="utf-8") as f:
        f.write(html)

    print("Reporte HTML generado en:", ruta_html)
    return ruta_html


if __name__ == "__main__":
    generar_reporte()