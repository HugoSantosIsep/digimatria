import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
import os
import math
import csv

# ==========================
# CONFIGURAÇÕES
# ==========================
arquivo_entrada = "dataset_sorted.csv"
pasta_saida = "Coord/2025/01"
os.makedirs(pasta_saida, exist_ok=True)

data_inicio = datetime(2025, 1, 1, 0, 0, 0)
horas_total = 6 * 30 * 24  # 6 meses
fator_degradacao = 1.02

# ==========================
# FUNÇÕES
# ==========================
def extrair_coordenadas(coord_string):
    pares = re.findall(r'\[(\d+),(\d+)\]', coord_string)
    return np.array([[float(x), float(y)] for x, y in pares])

def coordenadas_para_string(coords):
    return "//".join([f"[{round(x,2)},{round(y,2)}]" for x,y in coords])

def aplicar_degradacao(coords, fator):
    return coords * fator

# ==========================
# LER CSV
# ==========================
df_base = pd.read_csv(arquivo_entrada)
df_base = df_base.sort_values(by="Figura_name")

# ==========================
# BALANCEAMENTO
# ==========================
contagem_anomalias = df_base["AnomalyType"].value_counts()
max_anomalia = contagem_anomalias.max()

print("Distribuição original:")
print(contagem_anomalias)

# ==========================
# PROCESSAR POR Figura_name
# ==========================
for figura_name, df_figura in df_base.groupby("Figura_name"):

    figura_limpa = re.sub(r'[^a-zA-Z0-9_-]', '_', str(figura_name))
    nome_arquivo = f"{pasta_saida}/{figura_limpa}_degradacao.csv"

    print(f"\nProcessando figura: {figura_name}")

    with open(nome_arquivo, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)

        # cabeçalho
        writer.writerow([
            "Timestamp",
            "FacadeRoofID",
            "AnomalyType",
            "ID_Figura",
            "Figura_name",
            "Min_ID_Figura",
            "Coordinates (x,y)"
        ])

        for anomalia, df_anomalia in df_figura.groupby("AnomalyType"):

            n_atual = len(df_anomalia)
            fator_repeticao = math.ceil(max_anomalia / n_atual)

            print(f"  {anomalia} -> repetição {fator_repeticao}x")

            df_rep = pd.concat([df_anomalia]*fator_repeticao, ignore_index=True)

            for _, row in df_rep.iterrows():

                coords_atual = extrair_coordenadas(row["Coordinates (x,y)"])
                id_atual = row["ID_Figura"]

                for h in range(horas_total):

                    data_atual = data_inicio + timedelta(hours=h)

                    writer.writerow([
                        data_atual.strftime("%d/%m/%Y %H:%M:%S"),
                        row["FacadeRoofID"],
                        row["AnomalyType"],
                        id_atual,
                        row["Figura_name"],
                        row["Min_ID_Figura"],
                        coordenadas_para_string(coords_atual)
                    ])

                    coords_atual = aplicar_degradacao(coords_atual, fator_degradacao)
                    id_atual += 1

    print(f"Arquivo criado: {nome_arquivo}")