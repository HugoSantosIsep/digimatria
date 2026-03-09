import pandas as pd
from datetime import datetime, timedelta

# ==========================
# CONFIGURAÇÕES
# ==========================
arquivo_entrada = "dataset_sorted.csv"
arquivo_saida = "dados_degradacao_por_figura.csv"

data_inicio = datetime(2026, 1, 1, 0, 0, 0)
horas_total = 6 * 30 * 24  # 6 meses aproximado
incremento_area = 0.2
incremento_id = 1

# ==========================
# LER CSV BASE
# ==========================
df_base = pd.read_csv(arquivo_entrada)

registros = []

# ==========================
# PROCESSAR POR Figura_name
# ==========================
for figura, grupo in df_base.groupby("Figura_name"):

    for _, row in grupo.iterrows():

        data_atual = data_inicio  # reinicia para cada Figura_name
        area_atual = row["Area (cm2)"]
        id_atual = row["ID_Figura"]

        for h in range(horas_total):

            registros.append({
                "Timestamp": data_atual.strftime("%d/%m/%Y %H:%M:%S"),
                "FacadeRoofID": row["FacadeRoofID"],
                "AnomalyType": row["AnomalyType"],
                "Area (cm2)": round(area_atual, 6),
                "ID_Figura": id_atual,
                "Figura_name": figura,
                "Min_ID_Figura": row["Min_ID_Figura"]
            })

            # incrementos
            data_atual += timedelta(hours=1)
            area_atual += incremento_area
            id_atual += incremento_id

# ==========================
# SALVAR CSV
# ==========================
df_final = pd.DataFrame(registros)
df_final.to_csv(arquivo_saida, index=False)

print("Arquivo gerado com sucesso:", arquivo_saida)