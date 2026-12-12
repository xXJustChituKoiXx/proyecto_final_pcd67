import numpy as np
import pandas as pd


def _a_numerico_limpio(serie):
    limpia = (
        serie.astype(str)
        .str.strip()
        .replace(
            {
                "---": np.nan,
                "-": np.nan,
                "": np.nan,
                "nan": np.nan,
                "None": np.nan,
            }
        )
    )
    return pd.to_numeric(limpia, errors="coerce")


def _tiempo_a_segundos(valor):
    if pd.isna(valor):
        return np.nan

    texto = str(valor).strip()
    if texto in {"", "-", "---", "nan", "None", "NAN"}:
        return np.nan

    # Formato "M.SS.CC" (ej. "1.09.45" -> 69.45 seg)
    if texto.count(".") == 2 and ":" not in texto:
        partes = texto.split(".")
        try:
            minutos = float(partes[0])
            segundos = float(partes[1] + "." + partes[2])
            return minutos * 60.0 + segundos if minutos >= 0 and segundos >= 0 else np.nan
        except ValueError:
            return np.nan

    # Formato "M:SS.CC" o "M:SS" (ej. "1:09.45" -> 69.45 seg)
    if ":" in texto:
        partes = texto.split(":")
        if len(partes) == 2:
            try:
                minutos = float(partes[0])
                segundos = float(partes[1])
                return minutos * 60.0 + segundos if minutos >= 0 and segundos >= 0 else np.nan
            except ValueError:
                return np.nan

    # Ya viene en segundos (ej. "69.45")
    try:
        val = float(texto)
        return val if val > 0 else np.nan
    except ValueError:
        return np.nan


def _longitud_a_cuerpos(valor):
    if pd.isna(valor):
        return np.nan

    texto = str(valor).strip().upper().replace('"', "")
    if texto in {"", "-", "---", "NAN", "NONE"}:
        return np.nan

    equivalencias = {
        "NO": 0.05,
        "NS": 0.05,
        "SH": 0.10,
        "HD": 0.20,
        "NK": 0.30,
    }
    if texto in equivalencias:
        return equivalencias[texto]

    try:
        val = float(texto)
        return round(val, 3) if val >= 0 else np.nan
    except ValueError:
        pass

    texto_limpio = texto.replace(" ", "-")
    partes = texto_limpio.split("-")

    def _frac_a_float(frac):
        frac = frac.strip()
        if not frac:
            return 0.0
        if "/" in frac:
            num, den = frac.split("/", 1)
            den_num = float(den)
            if den_num == 0:
                return np.nan
            return float(num) / den_num
        return float(frac)

    try:
        if len(partes) == 1:
            res = _frac_a_float(partes[0])
            return round(res, 3) if pd.notna(res) and res >= 0 else np.nan
        if len(partes) == 2:
            e1 = _frac_a_float(partes[0])
            e2 = _frac_a_float(partes[1])
            if pd.isna(e1) or pd.isna(e2):
                return np.nan
            total = e1 + e2
            return round(total, 3) if total >= 0 else np.nan
    except ValueError:
        return np.nan

    return np.nan


def _parsear_parciales_seg(valor):
    if pd.isna(valor):
        return []
    texto = str(valor).strip().replace(":", ".")
    if texto in {"", "-", "---", "nan", "None", "NAN"}:
        return []
    partes = texto.replace(",", ".").split()
    numeros = []
    for p in partes:
        try:
            num = float(p)
            if num > 0:
                numeros.append(num)
        except ValueError:
            continue
    return numeros


def _enriquecer_sectional_time(df):
    if "sectional_time" not in df.columns:
        return df

    parciales_lista = df["sectional_time"].apply(_parsear_parciales_seg)

    # Versión legible con ":" para lectura rápida
    df["sectional_time"] = parciales_lista.apply(
        lambda lst: " ".join(f"{x:.2f}".replace(".", ":") for x in lst) if lst else np.nan
    )

    max_tramos = max((len(lst) for lst in parciales_lista), default=0)
    for i in range(max_tramos):
        col_name = f"parcial_{i + 1}"
        df[col_name] = parciales_lista.apply(
            lambda lst, idx=i: lst[idx] if idx < len(lst) else np.nan
        )

    df["tiempo_parcial_total_seg"] = parciales_lista.apply(
        lambda lst: round(sum(lst), 3) if lst else np.nan
    )
    df["remate_vs_inicio_seg"] = parciales_lista.apply(
        lambda lst: round(lst[-1] - lst[0], 3) if len(lst) >= 2 else np.nan
    )
    return df


def _clasificar_trayectoria(row):
    # 1 = falso_lider        (sale arriba r1 <= 3 y cae a posición >= 4)
    # 2 = caballo_sigiloso   (viene atrás r1 > 5 y remata en top 3: pos_fin <= 3)
    # 3 = consistente_arriba (mantiene ritmo arriba: r1 <= 4 y pos_fin <= 4 sin caer fuerte)
    # 4 = intermedio_estable (resto de trayectorias válidas)
    # 0 = sin_datos_tramo    (faltan datos en posición final o parciales)
    pos_fin = row["posicion_num"]
    r1 = row["running_position_1"]
    r_medio = row["pos_parcial_media"]

    if pd.isna(pos_fin) or pd.isna(r1) or pd.isna(r_medio):
        return 0
    if r1 <= 3 and pos_fin >= 4:
        return 1
    if r1 > 5 and pos_fin <= 3:
        return 2
    if r1 <= 4 and pos_fin <= 4:
        return 3
    return 4

def _clasificar_caso_especial(row):
    # Códigos numéricos para casos especiales (df_especiales):
    # 1 = retiro_previo    (WV, WV-A, WX, WX-A: no salió a la carrera)
    # 2 = incidente_carrera(PU, UR, FE, DNF, TNP: abandono/incidente en pista)
    # 3 = llegada_especial (DH u otra etiqueta con empate/detalle)
    # 4 = cuota_faltante   (win_odds ausente/'---' con posición numérica válida)
    # 0 = otro_especial    (cualquier otro caso no contemplado arriba)
    pos_raw = str(row.get("finishing_position", "")).strip().upper()
    pos_num = row.get("posicion_num")
    odds_num = row.get("win_odds")

    if pos_raw in {"WV", "WV-A", "WX", "WX-A"}:
        return 1
    if pos_raw in {"PU", "UR", "FE", "DNF", "TNP"}:
        return 2
    if pd.notna(pos_num) and pd.isna(odds_num):
        if "DH" in pos_raw:
            return 3
        return 4
    if "DH" in pos_raw:
        return 3
    return 0


def limpiar():
    ruta_horse = "../datos/race-result-horse.csv"
    ruta_race = "../datos/race-result-race.csv"
    salida_limpio = "../datos/carreras_limpio.csv"
    salida_especiales = "../resultados/casos_especiales.csv"

    horse = pd.read_csv(ruta_horse)
    race = pd.read_csv(ruta_race)

    horse = horse.drop_duplicates().copy()
    race = race.drop_duplicates(subset=["race_id"]).copy()

    # 1. Limpieza numérica con errors="coerce" (sin imputar 0)
    cols_num = [
        "win_odds",
        "actual_weight",
        "declared_horse_weight",
        "draw",
        "race_distance",
        "race_number",
    ]
    for col in cols_num:
        if col in horse.columns:
            horse[col] = _a_numerico_limpio(horse[col])
        elif col in race.columns:
            race[col] = _a_numerico_limpio(race[col])

    # Posición final numérica (ej. "4 DH" -> 4; "WV", "PU", "UR" -> NaN)
    pos_str = horse["finishing_position"].astype(str).str.strip()
    horse["posicion_num"] = pd.to_numeric(
        pos_str.str.extract(r"^(\d+)", expand=False),
        errors="coerce",
    )

    # 2. finish_time directo a segundos y length_behind_winner a decimal (ej. "1-1/4" -> 1.25)
    if "finish_time" in horse.columns:
        horse["finish_time"] = horse["finish_time"].apply(_tiempo_a_segundos)
    elif "finish_time" in race.columns:
        race["finish_time"] = race["finish_time"].apply(_tiempo_a_segundos)

    if "length_behind_winner" in horse.columns:
        horse["length_behind_winner"] = horse["length_behind_winner"].apply(_longitud_a_cuerpos)

    # 3. sectional_time con ":" y columnas numéricas por parcial
    if "sectional_time" in horse.columns:
        horse = _enriquecer_sectional_time(horse)
    elif "sectional_time" in race.columns:
        race = _enriquecer_sectional_time(race)

    # 4. Parciales running_position_1 a running_position_6 y trayectoria numérica
    cols_tramos = [
        "running_position_1",
        "running_position_2",
        "running_position_3",
        "running_position_4",
        "running_position_5",
        "running_position_6",
    ]
    tramos_existentes = [c for c in cols_tramos if c in horse.columns]
    for col in tramos_existentes:
        horse[col] = _a_numerico_limpio(horse[col])

    if tramos_existentes:
        horse["pos_parcial_media"] = horse[tramos_existentes].mean(axis=1)
        horse["cambio_tramo1_a_final"] = horse["running_position_1"] - horse["posicion_num"]
    else:
        horse["pos_parcial_media"] = np.nan
        horse["cambio_tramo1_a_final"] = np.nan

    horse["tipo_trayectoria"] = horse.apply(_clasificar_trayectoria, axis=1)

    # 5. Métricas base de apuestas (respetando NaN)
    horse["es_ganador"] = np.where(
        horse["posicion_num"].notna(),
        (horse["posicion_num"] == 1).astype(float),
        np.nan,
    )
    horse["es_top3"] = np.where(
        horse["posicion_num"].notna(),
        (horse["posicion_num"] <= 3).astype(float),
        np.nan,
    )
    horse["prob_implicita"] = np.where(
        horse["win_odds"] > 0,
        1.0 / horse["win_odds"],
        np.nan,
    )
    horse["retorno_plano"] = np.where(
        horse["es_ganador"].notna() & horse["win_odds"].notna(),
        horse["es_ganador"] * horse["win_odds"],
        np.nan,
    )

    # 6. Etiquetar y separar casos especiales para curiosidades y notas de limpieza
    horse["tipo_caso_especial"] = horse.apply(_clasificar_caso_especial, axis=1)
    mask_especiales = horse["posicion_num"].isna() | horse["win_odds"].isna()
    df_especiales = horse[mask_especiales].copy()

    # 7. Cruce con datos de carrera y orden cronológico por caballo
    df_limpio = horse.merge(race, on="race_id", how="left")

    cols_orden = [
        c
        for c in ["horse_id", "race_date", "race_number", "race_id"]
        if c in df_limpio.columns
    ]
    if cols_orden:
        df_limpio = df_limpio.sort_values(cols_orden).reset_index(drop=True)

    df_especiales.to_csv(salida_especiales, index=False)
    df_limpio.to_csv(salida_limpio, index=False)

    print("Limpio guardado en:", salida_limpio, "| Filas:", len(df_limpio))
    print("Especiales guardado en:", salida_especiales, "| Filas:", len(df_especiales))
    print("Conteo tipo_trayectoria:", df_limpio["tipo_trayectoria"].value_counts().to_dict())
    print("Conteo tipo_caso_especial:", df_especiales["tipo_caso_especial"].value_counts().to_dict())

    return df_limpio, df_especiales

if __name__ == "__main__":
    limpiar()