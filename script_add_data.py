import os
import pandas as pd

# Configurações
input_dir = './obra_processada'
output_file = 'consolidado_metricas_2016_2025.csv'

# Intervalo de anos desejado
anos_interesse = list(range(2016, 2025))

def consolidar_dados():
    lista_dfs = []

    print("Iniciando a consolidação...")

    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.startswith('metricas') and file.endswith('.csv'):
                file_path = os.path.join(root, file)

                try:
                    df = pd.read_csv(file_path)

                    # Garantir que existe coluna 'data'
                    if 'data' not in df.columns:
                        print(f"Sem coluna 'data': {file_path}")
                        continue

                    # Converter para datetime
                    df['data'] = pd.to_datetime(df['data'], errors='coerce')

                    # Filtrar anos desejados
                    df = df[df['data'].dt.year.isin(anos_interesse)]

                    if not df.empty:
                        lista_dfs.append(df)
                        print(f"Adicionado: {file_path}")

                except Exception as e:
                    print(f"Erro ao ler {file_path}: {e}")

    if lista_dfs:
        df_final = pd.concat(lista_dfs, ignore_index=True)

        # Ordenar por data
        df_final = df_final.sort_values(by='data')

        df_final.to_csv(output_file, index=False)

        print(f"\n--- Sucesso! ---")
        print(f"Arquivo consolidado gerado: {output_file}")
        print(f"Total de linhas: {len(df_final)}")
    else:
        print("Nenhum dado encontrado para os anos especificados.")

if __name__ == "__main__":
    consolidar_dados()