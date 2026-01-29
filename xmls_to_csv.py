import pandas as pd


csv = pd.read_excel('metricas_anomalias_faces_malha.xlsx', sheet_name='Anomalies00')

csv.to_csv('dataset_image.csv')