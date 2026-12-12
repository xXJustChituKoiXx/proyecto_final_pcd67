import json
import pandas as pd

def _resumen_df(df, nombre):
    nulos = df.isna().sum() 
    nulos_dict = {col: int(val) for col, val in nulos[nulos > 0].items()}

    numeric_columns = [
        "finishing_position",
        "win_odds",
        "actual_weight",
        "declared_horse_weight",
        "draw",
        "race_distance",
        "race_number",
    ]

    no_numericos = {}
    for col in numeric_columns:
        if col in df.columns:
            convertido = pd.to_numeric(df[col], errors="coerce")
            mask_no_num = convertido.isna() & df[col].notna()
            total = int(mask_no_num.sum())
            if total > 0:
                ejemplos = {
                    str(k): int(v)
                    for k, v in df.loc[mask_no_num, col].value_counts().head(5).items()
                }
                no_numericos[col] = {
                    "total_no_numericos": total,
                    "top_valores": ejemplos,
                }

    return {
        "archivo": nombre,
        "filas": int(df.shape[0]),
        "columnas": int(df.shape[1]),
        "duplicados_exactos": int(df.duplicated().sum()),
        "tipos_dato": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "nulos": nulos_dict,
        "valores_no_numericos": no_numericos,
    }


def explorar():
    ruta_horse = "../datos/race-result-horse.csv"
    ruta_race = "../datos/race-result-race.csv"
    salida_json = "../resultados/exploracion_inicial.json"

    horse_df = pd.read_csv(ruta_horse)
    race_df = pd.read_csv(ruta_race)

    reporte = {
        "horse": _resumen_df(horse_df, "race-result-horse.csv"),
        "race": _resumen_df(race_df, "race-result-race.csv"),
        "cruce_race_id": {
            "race_id_unicos_horse": int(horse_df["race_id"].nunique()),
            "race_id_unicos_race": int(race_df["race_id"].nunique()),
            "coincidencias": int(
                len(set(horse_df["race_id"]).intersection(set(race_df["race_id"])))
            ),
        },
    }

    with open(salida_json, "w", encoding="utf-8") as f:
        json.dump(reporte, f, indent=2, ensure_ascii=False)
        
    return reporte

explorar()