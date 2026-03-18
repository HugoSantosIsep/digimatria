import pandas as pd
from datetime import datetime, timedelta
import math
import ast

# ==========================
# CONFIGURAÇÕES
# ==========================
arquivo_entrada = "dataset_sorted.csv"
arquivo_saida = "obra/2025/dados_degradacao_por_figura_2025_1.csv"

data_inicio = datetime(2025, 1, 1, 0, 0, 0)
horas_total = 6 * 30 * 24  # 6 meses em horas
incremento_area = 0.2
incremento_id = 1

# ==========================
# FUNÇÕES
# ==========================
def escalar_poligono(lista_coords, fator):
    if not lista_coords:
        return []

    xs = [x for x, y in lista_coords]
    ys = [y for x, y in lista_coords]

    centro_x = sum(xs) / len(xs)
    centro_y = sum(ys) / len(ys)

    novos_coords = []
    for x, y in lista_coords:
        novo_x = centro_x + (x - centro_x) * fator
        novo_y = centro_y + (y - centro_y) * fator
        novos_coords.append([round(novo_x, 6), round(novo_y, 6)])
    return novos_coords

def coords_to_string(lista_coords):
    return "//".join([f"[{x},{y}]" for x, y in lista_coords])

def parse_coords(s):
    try:
        partes = s.split("//")
        coords = [ast.literal_eval(p) for p in partes]
        return coords
    except:
        return []

# ==========================
# LER CSV
# ==========================
df_base = pd.read_csv(arquivo_entrada)

# ==========================
# GERAR REGISTROS
# ==========================
registros = []

for _, row in df_base.iterrows():
    area_atual = row["Area (cm2)"]
    id_atual = row["ID_Figura"]
    lista_coords = parse_coords(row["Coordinates (x,y)"])

    for h in range(horas_total):
        data_atual = data_inicio + timedelta(hours=h)

        # Fator de escala baseado na área, evitando divisão por zero
        area_original = row["Area (cm2)"]
        if area_original > 0:
            fator = math.sqrt(area_atual / area_original)
        else:
            fator = 1  # mantém o polígono original se a área for zero

        coords_escaladas = escalar_poligono(lista_coords, fator)
        coords_string = coords_to_string(coords_escaladas)

        registro = {
            "Timestamp": data_atual.strftime("%d/%m/%Y %H:%M:%S"),
            "FacadeRoofID": row["FacadeRoofID"],
            "AnomalyType": row["AnomalyType"],
            "Coordinates (x,y)": coords_string,
            "Area (cm2)": round(area_atual, 6),
            "ID_Figura": id_atual,
            "Figura_name": row["Figura_name"],
            "Min_ID_Figura": row.get("Min_ID_Figura", 0)
        }

        registros.append(registro)

        # incrementos
        area_atual += incremento_area
        id_atual += incremento_id

# ==========================
# SALVAR CSV
# ==========================
df_final = pd.DataFrame(registros)
df_final.to_csv(arquivo_saida, index=False)

print("\nArquivo gerado:", arquivo_saida)