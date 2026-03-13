import pandas as pd
from datetime import datetime, timedelta
import math

# ==========================
# CONFIGURAÇÕES
# ==========================
arquivo_entrada = "dataset_sorted.csv"
arquivo_saida = "dataset/2027/dados_degradacao_por_figura_balanceado_2027_6.csv"

data_inicio = datetime(2027, 7, 1, 0, 0, 0)
horas_total = 6 * 30 * 24  # 6 meses em horas
incremento_area = 0.95
incremento_id = 1

# ==========================
# LER CSV
# ==========================
df_base = pd.read_csv(arquivo_entrada)

# ==========================
# BALANCEAMENTO
# ==========================
contagem_anomalias = df_base["AnomalyType"].value_counts()
max_anomalia = contagem_anomalias.max()
print("Distribuição original:")
print(contagem_anomalias)

# ==========================
# GERAR REGISTROS
# ==========================
registros = []

for anomalia, df_anomalia in df_base.groupby("AnomalyType"):
    n_atual = len(df_anomalia)
    fator_repeticao = math.ceil(max_anomalia / n_atual)
    print(f"AnomalyType {anomalia} -> repetição {fator_repeticao}x")

    df_rep = pd.concat([df_anomalia]*fator_repeticao, ignore_index=True)

    for _, row in df_rep.iterrows():
        area_atual = row["Area (cm2)"]
        id_atual = row["ID_Figura"]

        for h in range(horas_total):
            data_atual = data_inicio + timedelta(hours=h)

            registros.append({
                "Timestamp": data_atual.strftime("%d/%m/%Y %H:%M:%S"),
                "FacadeRoofID": row["FacadeRoofID"],
                "AnomalyType": row["AnomalyType"],
                "Area (cm2)": round(area_atual, 6),
                "ID_Figura": id_atual,
                "Figura_name": row["Figura_name"],
                "Min_ID_Figura": row["Min_ID_Figura"]
            })

            # incrementos
            area_atual += incremento_area
            id_atual += incremento_id

# ==========================
# SALVAR CSV
# ==========================
df_final = pd.DataFrame(registros)
df_final.to_csv(arquivo_saida, index=False)

print("\nArquivo gerado:", arquivo_saida)
print("\nDistribuição final:")
print(df_final["AnomalyType"].value_counts())