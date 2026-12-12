import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def _guardar_fig(ruta):
    plt.tight_layout()
    plt.savefig(ruta, dpi=180)
    plt.close()
    print("Guardada:", ruta)


def graficar_hallazgo_1(h1_jockeys, h1_trainers):
    # Grafica 1A: Top 8 Jinetes (>=100 montas) por retorno plano y tasa de victoria
    if h1_jockeys is not None and not h1_jockeys.empty:
        top_j = h1_jockeys.head(8).copy()

        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        sns.barplot(
            data=top_j,
            y="jockey",
            x="retorno_plano_prom",
            ax=axes[0],
            color="#2b7bba",
        )
        axes[0].axvline(
            1.0,
            color="red",
            linestyle="--",
            linewidth=1.2,
            label="Equilibrio (1.0)",
        )
        axes[0].set_title("Top 8 Jinetes (>=100 montas) por retorno plano")
        axes[0].set_xlabel("Retorno plano promedio")
        axes[0].set_ylabel("Jinete")
        axes[0].legend()

        sns.barplot(
            data=top_j,
            y="jockey",
            x="win_rate_pct",
            ax=axes[1],
            color="#4daf4a",
        )
        axes[1].set_title("Tasa de victoria (%) de esos mismos jinetes")
        axes[1].set_xlabel("Win Rate (%)")
        axes[1].set_ylabel("")

        _guardar_fig("../resultados/fig1_jinetes_retorno_efectividad.png")

        # Grafica 1B: Cuadrante Efectividad vs. Retorno plano en jinetes
        plt.figure(figsize=(9.5, 5.5))
        sns.scatterplot(
            data=h1_jockeys,
            x="win_rate_pct",
            y="retorno_plano_prom",
            size="entradas",
            sizes=(50, 300),
            alpha=0.8,
            color="#2b7bba",
        )
        plt.axhline(
            1.0,
            color="red",
            linestyle="--",
            linewidth=1.2,
            label="Equilibrio (1.0)",
        )

        # Etiquetar los de mayor retorno y los de mayor win rate para contraste
        destacados = pd.concat(
            [
                h1_jockeys.sort_values("retorno_plano_prom", ascending=False).head(6),
                h1_jockeys.sort_values("win_rate_pct", ascending=False).head(4),
            ]
        ).drop_duplicates(subset=["jockey"])

        for _, fila in destacados.iterrows():
            plt.text(
                fila["win_rate_pct"] + 0.35,
                fila["retorno_plano_prom"],
                str(fila["jockey"]),
                fontsize=8.5,
            )

        plt.title("Efectividad vs. Retorno plano en jinetes (>=100 entradas)")
        plt.xlabel("Tasa de victoria (%)")
        plt.ylabel("Retorno plano promedio")
        plt.legend(loc="best")
        _guardar_fig("../resultados/fig1b_cuadrante_jinetes.png")

    # Grafica 2: Top 8 Entrenadores (>=100 entradas) por retorno plano y tasa de victoria
    if h1_trainers is not None and not h1_trainers.empty:
        top_t = h1_trainers.head(8).copy()

        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        sns.barplot(
            data=top_t,
            y="trainer",
            x="retorno_plano_prom",
            ax=axes[0],
            color="#e07a38",
        )
        axes[0].axvline(
            1.0,
            color="red",
            linestyle="--",
            linewidth=1.2,
            label="Equilibrio (1.0)",
        )
        axes[0].set_title("Top 8 Entrenadores (>=100 entradas) por retorno plano")
        axes[0].set_xlabel("Retorno plano promedio")
        axes[0].set_ylabel("Entrenador")
        axes[0].legend()

        sns.barplot(
            data=top_t,
            y="trainer",
            x="win_rate_pct",
            ax=axes[1],
            color="#7570b3",
        )
        axes[1].set_title("Tasa de victoria (%) de esos mismos entrenadores")
        axes[1].set_xlabel("Win Rate (%)")
        axes[1].set_ylabel("")

        _guardar_fig("../resultados/fig2_entrenadores_retorno_efectividad.png")


def graficar_hallazgo_2(h2_pista, h2_pista_tray):
    # Grafica 3: Remate vs. inicio (seg) y retorno plano por condicion de pista
    if h2_pista is not None and not h2_pista.empty:
        df_p = h2_pista.copy()

        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        sns.barplot(
            data=df_p,
            y="track_condition",
            x="remate_vs_inicio_seg_prom",
            ax=axes[0],
            color="#377eb8",
        )
        axes[0].axvline(
            0.0,
            color="black",
            linestyle="--",
            linewidth=1,
            label="Ritmo parejo (0s)",
        )
        axes[0].set_title("Remate vs. inicio (seg) por condicion de pista")
        axes[0].set_xlabel("Ultimo parcial - Primer parcial (seg)")
        axes[0].set_ylabel("Condicion de pista")
        axes[0].legend()

        sns.barplot(
            data=df_p,
            y="track_condition",
            x="retorno_plano_prom",
            ax=axes[1],
            color="#ff7f00",
        )
        axes[1].axvline(
            1.0,
            color="red",
            linestyle="--",
            linewidth=1.2,
            label="Equilibrio (1.0)",
        )
        axes[1].set_title("Retorno plano promedio por condicion de pista")
        axes[1].set_xlabel("Retorno plano promedio")
        axes[1].set_ylabel("")
        axes[1].legend()

        _guardar_fig("../resultados/fig3_pista_remate_retorno.png")

    # Grafica 4 (Heatmap doble): Win rate (%) y Conteo de registros (n)
    if h2_pista_tray is not None and not h2_pista_tray.empty:
        etiquetas_tray = {
            1: "1: Falso lider",
            2: "2: Caballo sigiloso",
            3: "3: Consistente arriba",
            4: "4: Intermedio/estable",
        }
        df_pt = h2_pista_tray.copy()
        df_pt["tray_label"] = df_pt["tipo_trayectoria"].map(etiquetas_tray)

        piv_win = df_pt.pivot(
            index="track_condition",
            columns="tray_label",
            values="win_rate_pct",
        )
        piv_n = (
            df_pt.pivot(
                index="track_condition",
                columns="tray_label",
                values="entradas",
            )
            .fillna(0)
            .astype(int)
        )

        fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
        sns.heatmap(
            piv_win,
            annot=True,
            fmt=".1f",
            cmap="YlGnBu",
            ax=axes[0],
            cbar_kws={"label": "Win Rate (%)"},
        )
        axes[0].set_title("Tasa de victoria (%) - Pista vs. Trayectoria")
        axes[0].set_xlabel("Tipo de trayectoria")
        axes[0].set_ylabel("Condicion de pista")

        sns.heatmap(
            piv_n,
            annot=True,
            fmt="d",
            cmap="Greys",
            ax=axes[1],
            cbar_kws={"label": "Registros (n)"},
        )
        axes[1].set_title("Numero de registros (n) por celda")
        axes[1].set_xlabel("Tipo de trayectoria")
        axes[1].set_ylabel("")

        _guardar_fig("../resultados/fig4_heatmap_pista_trayectoria.png")


def graficar_hallazgo_3(h3_cuotas):
    # Grafica 5: Win rate (%) y Retorno plano promedio por rango de cuota
    if h3_cuotas is None or h3_cuotas.empty:
        return

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))
    sns.barplot(
        data=h3_cuotas,
        x="rango_cuota",
        y="win_rate_pct",
        ax=axes[0],
        color="#2b7bba",
    )
    axes[0].set_title("Tasa de victoria (%) por rango de cuota")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Win Rate (%)")
    axes[0].tick_params(axis="x", rotation=22)

    sns.barplot(
        data=h3_cuotas,
        x="rango_cuota",
        y="retorno_plano_prom",
        ax=axes[1],
        color="#1b9e77",
    )
    axes[1].axhline(
        1.0,
        color="red",
        linestyle="--",
        linewidth=1.2,
        label="Equilibrio (1.0)",
    )
    axes[1].set_title("Retorno plano promedio por rango de cuota")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Retorno plano promedio")
    axes[1].tick_params(axis="x", rotation=22)
    axes[1].legend()

    _guardar_fig("../resultados/fig5_rangos_cuota_efectividad_retorno.png")


def graficar_correlaciones_eda(df):
    # Grafica 6 (Heatmap): Matriz de correlacion numerica
    candidatas = [
        "win_odds",
        "prob_implicita",
        "posicion_num",
        "draw",
        "finish_time",
        "length_behind_winner",
        "cambio_tramo1_a_final",
        "remate_vs_inicio_seg",
    ]
    cols_validas = [c for c in candidatas if c in df.columns]
    if len(cols_validas) < 2:
        return

    corr = df[cols_validas].corr(numeric_only=True)
    plt.figure(figsize=(8.5, 6.5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1)
    plt.title("Matriz de correlacion - Variables clave de carrera y apuestas")
    _guardar_fig("../resultados/fig6_heatmap_correlaciones.png")


def visualizar():
    sns.set_theme(style="whitegrid")

    df_limpio = pd.read_csv("../datos/carreras_limpio.csv")
    h1_jockeys = pd.read_csv("../resultados/h1_jinetes.csv")
    h1_trainers = pd.read_csv("../resultados/h1_entrenadores.csv")
    h2_pista = pd.read_csv("../resultados/h2_condicion_pista.csv")

    try:
        h2_pista_tray = pd.read_csv("../resultados/h2_pista_trayectoria.csv")
    except FileNotFoundError:
        h2_pista_tray = pd.DataFrame()

    h3_cuotas = pd.read_csv("../resultados/h3_rangos_cuota.csv")

    graficar_hallazgo_1(h1_jockeys, h1_trainers)
    graficar_hallazgo_2(h2_pista, h2_pista_tray)
    graficar_hallazgo_3(h3_cuotas)
    graficar_correlaciones_eda(df_limpio)


if __name__ == "__main__":
    visualizar()