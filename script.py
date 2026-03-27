import os
import pandas as pd
from datetime import datetime
import re

# Diretório com os arquivos
input_dir = './obra_processada'


def extrair_data_de_string(s):
    """
    Tenta extrair uma data no formato dd_mm_yyyy ou dd-mm-yyyy de uma string.
    Retorna um datetime ou None se não encontrar.
    """
    padroes = [r'(\d{2})[_-](\d{2})[_-](\d{4})']  # dd_mm_yyyy ou dd-mm-yyyy
    for padrao in padroes:
        match = re.search(padrao, s)
        if match:
            dia, mes, ano = match.groups()
            try:
                return datetime(int(ano), int(mes), int(dia))
            except:
                continue
    return None


def adicionar_data_em_ficheiros():
    print("Procurando arquivos sem coluna 'data'...")

    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.startswith('metricas') and file.endswith('.csv'):
                file_path = os.path.join(root, file)

                try:
                    df = pd.read_csv(file_path)

                    if 'data' not in df.columns:
                        # Primeiro tenta a pasta
                        data_extraida = None
                        for parte in root.split(os.sep):
                            data_extraida = extrair_data_de_string(parte)
                            if data_extraida:
                                break

                        # Se não encontrou na pasta, tenta no nome do arquivo
                        if data_extraida is None:
                            data_extraida = extrair_data_de_string(file)

                        if data_extraida is None:
                            print(f"Não foi possível extrair data de {file_path}")
                            continue

                        # Adicionar a coluna 'data' como primeira coluna
                        df.insert(0, 'data', data_extraida)

                        # Salvar o arquivo atualizado
                        df.to_csv(file_path, index=False)
                        print(f"Adicionada coluna 'data' como primeira coluna em: {file_path}")

                except Exception as e:
                    print(f"Erro ao processar {file_path}: {e}")


if __name__ == "__main__":
    adicionar_data_em_ficheiros()