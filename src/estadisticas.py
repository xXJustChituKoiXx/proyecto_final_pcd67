import numpy as np
import pandas as pd


def _hallazgo_1_jinetes_y_entrenadores(df, min_entradas=100):
    # =========================================================================
    # HALLAZGO 1: Jinetes (jockey) y Entrenadores (trainer)
    # Evalua efectividad (win rate y top 3) frente a retorno plano promedio
    # tomando como referencia el equilibrio (1.0) y filtrando por volumen.
    # =========================================================================
    val = df.dropna(subset=["posicion_num", "win_odds"]).copy()
    val = val[val["win_odds"] > 0].copy()
    val["es_ganador"] = (val["posicion_num"] == 1).astype(float)
    val["es_top3"] = (val["posicion_num"] <= 3).astype(float)
    val["retorno_plano"] = val["es_ganador"] * val["win_odds"]

    resumen_jockey = pd.DataFrame()
    if "jockey" in val.columns:
        j_grp = (
            val.groupby("jockey")
            .agg(
                entradas=("es_ganador", "count"),
                win_rate_pct=("es_ganador", lambda s: round(s.mean() * 100, 2)),
                top3_rate_pct=("es_top3", lambda s: round(s.mean() * 100, 2)),
                cuota_promedio=("win_odds", lambda s: round(s.mean(), 2)),
                retorno_plano_prom=("retorno_plano", lambda s: round(s.mean(), 3)),
            )
            .reset_index()
        )
        resumen_jockey = (
            j_grp[j_grp["entradas"] >= min_entradas]
            .sort_values("retorno_plano_prom", ascending=False)
            .reset_index(drop=True)
        )

    resumen_trainer = pd.DataFrame()
    if "trainer" in val.columns:
        t_grp = (
            val.groupby("trainer")
            .agg(
                entradas=("es_ganador", "count"),
                win_rate_pct=("es_ganador", lambda s: round(s.mean() * 100, 2)),
                top3_rate_pct=("es_top3", lambda s: round(s.mean() * 100, 2)),
                cuota_promedio=("win_odds", lambda s: round(s.mean(), 2)),
                retorno_plano_prom=("retorno_plano", lambda s: round(s.mean(), 3)),
            )
            .reset_index()
        )
        resumen_trainer = (
            t_grp[t_grp["entradas"] >= min_entradas]
            .sort_values("retorno_plano_prom", ascending=False)
            .reset_index(drop=True)
        )

    return resumen_jockey, resumen_trainer


def _hallazgo_2_pista_y_remate(df):
    # =========================================================================
    # HALLAZGO 2: Condicion de pista (track_condition) vs. Remate y Trayectoria
    # Resume efectividad, retorno plano y remate_vs_inicio_seg por condicion
    # de pista, ademas del cruce pista x tipo_trayectoria con conteo n.
    # =========================================================================
    if "track_condition" not in df.columns:
        return pd.DataFrame(), pd.DataFrame()

    sub = df.dropna(subset=["track_condition", "posicion_num"]).copy()
    sub["es_ganador"] = (sub["posicion_num"] == 1).astype(float)
    sub["es_top3"] = (sub["posicion_num"] <= 3).astype(float)
    sub["retorno_plano"] = np.where(
        sub["win_odds"].notna(),
        sub["es_ganador"] * sub["win_odds"],
        np.nan,
    )

    agg_dict = {
        "entradas": ("es_ganador", "count"),
        "win_rate_pct": ("es_ganador", lambda s: round(s.mean() * 100, 2)),
        "top3_rate_pct": ("es_top3", lambda s: round(s.mean() * 100, 2)),
        "retorno_plano_prom": ("retorno_plano", lambda s: round(s.mean(), 3)),
    }
    if "remate_vs_inicio_seg" in sub.columns:
        agg_dict["remate_vs_inicio_seg_prom"] = (
            "remate_vs_inicio_seg",
            lambda s: round(s.mean(), 3),
        )

    resumen_pista = (
        sub.groupby("track_condition")
        .agg(**agg_dict)
        .reset_index()
        .sort_values("entradas", ascending=False)
        .reset_index(drop=True)
    )

    cruce_pista_tray = pd.DataFrame()
    if "tipo_trayectoria" in sub.columns:
        sub_t = sub[sub["tipo_trayectoria"].isin([1, 2, 3, 4])].copy()
        cruce_pista_tray = (
            sub_t.groupby(["track_condition", "tipo_trayectoria"])
            .agg(
                entradas=("es_ganador", "count"),
                win_rate_pct=("es_ganador", lambda s: round(s.mean() * 100, 2)),
                top3_rate_pct=("es_top3", lambda s: round(s.mean() * 100, 2)),
                retorno_plano_prom=("retorno_plano", lambda s: round(s.mean(), 3)),
            )
            .reset_index()
        )

    return resumen_pista, cruce_pista_tray


def _hallazgo_3_rangos_cuota(df):
    # =========================================================================
    # HALLAZGO 3: Rangos de cuota (win_odds)
    # Analiza efectividad y retorno plano promedio por tramo de cuota, desde
    # favoritos (<= 2.5) hasta cuotas largas (50.0+), frente al equilibrio (1.0).
    # =========================================================================
    if "win_odds" not in df.columns:
        return pd.DataFrame()

    val = df.dropna(subset=["posicion_num", "win_odds"]).copy()
    val = val[val["win_odds"] > 0].copy()
    val["es_ganador"] = (val["posicion_num"] == 1).astype(float)
    val["es_top3"] = (val["posicion_num"] <= 3).astype(float)
    val["retorno_plano"] = val["es_ganador"] * val["win_odds"]

    bins = [0.0, 2.5, 5.0, 10.0, 20.0, 50.0, 9999.0]
    etiquetas = [
        "<= 2.5 (Favorito)",
        "2.5 - 5.0",
        "5.0 - 10.0",
        "10.0 - 20.0",
        "20.0 - 50.0",
        "50.0+ (Outsider)",
    ]
    val["rango_cuota"] = pd.cut(
        val["win_odds"],
        bins=bins,
        labels=etiquetas,
        include_lowest=True,
    )

    resumen_cuotas = (
        val.groupby("rango_cuota", observed=False)
        .agg(
            entradas=("es_ganador", "count"),
            win_rate_pct=("es_ganador", lambda s: round(s.mean() * 100, 2)),
            top3_rate_pct=("es_top3", lambda s: round(s.mean() * 100, 2)),
            cuota_promedio=("win_odds", lambda s: round(s.mean(), 2)),
            retorno_plano_prom=("retorno_plano", lambda s: round(s.mean(), 3)),
        )
        .reset_index()
    )
    resumen_cuotas["ganancia_neta_prom"] = (
        resumen_cuotas["retorno_plano_prom"] - 1.0
    ).round(3)

    return resumen_cuotas


def calcular_estadisticas():
    ruta_limpio = "../datos/carreras_limpio.csv"
    df = pd.read_csv(ruta_limpio)

    h1_jockeys, h1_trainers = _hallazgo_1_jinetes_y_entrenadores(df, min_entradas=100)
    h2_pista, h2_pista_tray = _hallazgo_2_pista_y_remate(df)
    h3_cuotas = _hallazgo_3_rangos_cuota(df)

    if not h1_jockeys.empty:
        h1_jockeys.to_csv("../resultados/h1_jinetes.csv", index=False)
    if not h1_trainers.empty:
        h1_trainers.to_csv("../resultados/h1_entrenadores.csv", index=False)
    if not h2_pista.empty:
        h2_pista.to_csv("../resultados/h2_condicion_pista.csv", index=False)
    if not h2_pista_tray.empty:
        h2_pista_tray.to_csv("../resultados/h2_pista_trayectoria.csv", index=False)
    if not h3_cuotas.empty:
        h3_cuotas.to_csv("../resultados/h3_rangos_cuota.csv", index=False)

    print("=== HALLAZGO 1A: TOP 10 JINETES (>=100 ENTRADAS POR RETORNO) ===")
    print(h1_jockeys.head(10).to_string(index=False))

    print("\n=== HALLAZGO 1B: TOP 10 ENTRENADORES (>=100 ENTRADAS POR RETORNO) ===")
    print(h1_trainers.head(10).to_string(index=False))

    print("\n=== HALLAZGO 2: CONDICION DE PISTA Y REMATE ===")
    print(h2_pista.to_string(index=False))

    print("\n=== HALLAZGO 3: RANGOS DE CUOTA (WIN_ODDS) ===")
    print(h3_cuotas.to_string(index=False))

    return h1_jockeys, h1_trainers, h2_pista, h2_pista_tray, h3_cuotas


if __name__ == "__main__":
    calcular_estadisticas()