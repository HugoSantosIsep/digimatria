import joblib
import pandas as pd
import numpy as np
import cv2
import math
import os


# =====================================================================
# 1. FUNÇÃO AJUSTADA PARA DESENHAR USANDO O CENTRÓIDE DO DATASET
# =====================================================================
def desenhar_seta_com_centroide(caminho_imagem, cx, cy, angulo_pred_deg, caminho_salvar=None):
    img = cv2.imread(caminho_imagem)
    if img is None:
        print(f"Erro ao carregar a imagem: {caminho_imagem}")
        return

    if len(img.shape) == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

    # Convertemos o centróide para inteiro (OpenCV exige coordenadas inteiras em pixels)
    cX = int(round(cx))
    cY = int(round(cy))

    # Converter o ângulo previsto para o plano do OpenCV (Y invertido)
    angulo_rad = math.radians(angulo_pred_deg)
    comprimento_seta = 120  # Aumentei um pouco caso suas imagens sejam muito grandes (baseado nos centróides > 3000)

    fim_X = int(cX + comprimento_seta * math.cos(angulo_rad))
    fim_Y = int(cY - comprimento_seta * math.sin(angulo_rad))  # Sinal '-' corrige o eixo Y do arctan2

    # --- Desenhar os elementos gráficos ---
    cor_seta = (0, 0, 255)  # Vermelho (BGR)
    cor_centro = (0, 255, 0)  # Verde

    # Desenha a seta de propagação a partir do centróide fornecido
    cv2.arrowedLine(img, (cX, cY), (fim_X, fim_Y), cor_seta, 4, tipLength=0.2)
    # Desenha o ponto do centróide
    cv2.circle(img, (cX, cY), 8, cor_centro, -1)

    # --- Adicionar a legenda ---
    texto = f"Pred: {angulo_pred_deg:.1f} deg"

    # Para não cobrir o dano, colocamos o texto um pouco afastado do centróide
    posicao_texto = (cX - 80, cY - 30)
    fonte = cv2.FONT_HERSHEY_SIMPLEX
    escala_fonte = 0.8

    # Contorno preto (melhora leitura em fundos claros ou escuros)
    cv2.putText(img, texto, posicao_texto, fonte, escala_fonte, (0, 0, 0), 5, cv2.LINE_AA)
    # Texto branco principal
    cv2.putText(img, texto, posicao_texto, fonte, escala_fonte, (255, 255, 255), 2, cv2.LINE_AA)

    # --- Salvar ou Exibir ---
    if caminho_salvar:
        os.makedirs(os.path.dirname(caminho_salvar), exist_ok=True)
        cv2.imwrite(caminho_salvar, img)
    else:
        cv2.imshow("Predicao de Orientacao", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


# =====================================================================
# 2. SCRIPT PRINCIPAL DE CARREGAMENTO E PREDIÇÃO
# =====================================================================
if __name__ == "__main__":

    # 1. Carregar o modelo treinado (usando a estrutura de dicionário)
    print("Carregando o modelo...")
    pacote = joblib.load("model/orientation_model.pkl")
    best_model = pacote["model"]
    metadata = pacote["metadata"]
    print(f"Modelo carregado com sucesso! Metadados: {metadata}")

    # 2. Carregar os dados de teste (o CSV que você exemplificou)
    df_test = pd.read_csv("dataset/Coords_data_test.csv")

    # 3. Separar as features exatamente como você usou no seu X_train
    # ATENÇÃO: Substitua a lista abaixo pelas colunas exatas que alimentam o seu modelo
    colunas_features = df_test.drop(columns=['sin_2theta', 'cos_2theta']).columns
    X_test = df_test[colunas_features]

    # 4. Executar a predição matemática (Seu bloco de código)
    print("Executando predições de ângulo...")
    y_pred = best_model.predict(X_test)

    sin_pred = y_pred[:, 0]
    cos_pred = y_pred[:, 1]

    angle_theta = np.arctan2(sin_pred, cos_pred)
    theta = 0.5 * angle_theta
    y_pred_angle = np.degrees(theta) % 180

    # Adiciona a predição ao DataFrame para facilitar o mapeamento no loop
    df_test['angulo_predito'] = y_pred_angle

    # 5. Configuração dos caminhos de pastas
    pasta_imagens_originais = "previews_degradacao_temporal/metricas_anomalias_faces_malha_degradacao_t20_10a_00m/overlay"
    pasta_resultados = "result_image"

    print("Iniciando a geração das imagens com setas...")

    # 6. Loop linha por linha para gerar as imagens marcadas
    for idx, row in df_test.iterrows():
        # Constrói o nome do arquivo baseado na coluna Figura_name (ex: se for 1, vira 'figura_1.png')
        # Ajuste a extensão para .jpg ou .png conforme o seu padrão real
        sufixo_figura = int(row['Figura_name'])
        nome_arquivo_imagem = f"figura_{sufixo_figura}_overlay.png"

        caminho_entrada = os.path.join(pasta_imagens_originais, nome_arquivo_imagem)
        caminho_saida = os.path.join(pasta_resultados, f"pred_{nome_arquivo_imagem}")

        # Coleta os centróides reais do CSV
        cx_real = row['centroid_x']
        cy_real = row['centroid_y']
        angulo_previsto = row['angulo_predito']

        # Verifica se o arquivo de imagem realmente existe na pasta antes de tentar abrir
        if os.path.exists(caminho_entrada):
            desenhar_seta_com_centroide(
                caminho_imagem=caminho_entrada,
                cx=cx_real,
                cy=cy_real,
                angulo_pred_deg=angulo_previsto,
                caminho_salvar=caminho_saida
            )
        else:
            print(f"Aviso: Imagem correspondente não encontrada: {caminho_entrada}")

    print(f"Processo finalizado! Imagens salvas na pasta: '{pasta_resultados}'")