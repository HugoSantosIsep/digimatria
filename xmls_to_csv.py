import pandas as pd
import os

pasta_entrada = 'excel'
pasta_saida = 'output'

# garante que a pasta de saída existe
os.makedirs(pasta_saida, exist_ok=True)

for ficheiro in os.listdir(pasta_entrada):
    if ficheiro.endswith('.xlsx'):
        caminho_excel = os.path.join(pasta_entrada, ficheiro)

        # lê o Excel (ajusta o nome da sheet se necessário)
        df = pd.read_excel(caminho_excel, sheet_name='Anomalies00')

        # cria nome do CSV com base no Excel
        nome_csv = os.path.splitext(ficheiro)[0] + '.csv'
        caminho_csv = os.path.join(pasta_saida, nome_csv)

        # guarda em CSV
        df.to_csv(caminho_csv, index=False)

        print(f'Convertido: {ficheiro} -> {nome_csv}')