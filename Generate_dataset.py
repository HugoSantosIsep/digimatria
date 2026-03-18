import pandas as pd
from pathlib import Path
from datetime import datetime
import re

# Configurações de caminho e datas
diretorio_base = Path('obra')
data_inicio = datetime(2025, 7, 1)
data_fim = datetime(2034, 1, 1)

# Regex para extrair tXX, XXa, XXm do nome do arquivo
# Exemplo: t01_00a_06m -> t=01, anos=00, meses=06
regex_pattern = r"t(\d+)_(\d+)a_(\d+)m"

lista_dataframes = []

print("🚀 Iniciando processamento...")

for pasta_ano in diretorio_base.iterdir():
    if pasta_ano.is_dir() and pasta_ano.name.isdigit():
        ano = int(pasta_ano.name)

        if 2025 <= ano <= 2034:
            for pasta_data in pasta_ano.iterdir():
                if not pasta_data.is_dir():
                    continue

                try:
                    data_atual = datetime.strptime(pasta_data.name, '%d_%m_%Y')

                    if data_inicio <= data_atual <= data_fim:
                        pasta_ps = pasta_data / 'pred' / 'ps'

                        if pasta_ps.exists():
                            # Busca pelo padrão do ficheiro
                            for caminho_csv in pasta_ps.glob("metricas_anomalias_faces_malha_degradacao_*.csv"):
                                print(f"📂 Lendo: {caminho_csv.name}")

                                df = pd.read_csv(caminho_csv)

                                # Extração de metadados do nome do ficheiro
                                match = re.search(regex_pattern, caminho_csv.name)
                                if match:
                                    df['tempo_t'] = match.group(1)
                                    df['anos_degradacao'] = match.group(2)
                                    df['meses_degradacao'] = match.group(3)

                                # Metadados da pasta
                                df['data_referencia'] = data_atual
                                df['arquivo_origem'] = caminho_csv.name

                                lista_dataframes.append(df)

                except ValueError:
                    continue

# Consolidação Final
if lista_dataframes:
    df_final = pd.concat(lista_dataframes, ignore_index=True)

    # Ordenar por data e depois pelo tempo 't'
    df_final = df_final.sort_values(by=['data_referencia', 'tempo_t'])

    output = 'metricas_degradacao_consolidado.csv'
    df_final.to_csv(output, index=False, encoding='utf-8-sig')  # utf-8-sig para abrir direto no Excel
    print(f"\n✅ Concluído! Arquivo gerado: {output}")
    print(f"📊 Total de linhas: {len(df_final)}")
else:
    print("\n❌ Nenhum ficheiro encontrado no intervalo especificado.")