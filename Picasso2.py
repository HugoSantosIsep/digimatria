import joblib
import pandas as pd
import numpy as np
import cv2
import math
import os
import json


# =====================================================================
# 1. FUNÇÃO AJUSTADA PARA LER O TEU FORMATO ESPECÍFICO DE JSON
# =====================================================================
def obter_poligono_do_json(caminho_json, sufixo_figura, id_figura):
    """
    Busca no JSON o polígono correspondente ao sufixo_figura e id_figura.
    Estrutura esperada do det_id: 'Figura_{sufixo_figura}#{id_figura}'
    Exemplo: 'Figura_1#0' ou 'Figura_100#1'
    """
    if not os.path.exists(caminho_json):
        print(f"Aviso: Arquivo JSON não encontrado em '{caminho_json}'")
        return None

    try:
        with open(caminho_json, 'r', encoding='utf-8') as f:
            dados_json = json.load(f)

        # Acessa o dicionário 'data'
        data_dict = dados_json.get("data", {})

        # Nome da chave no JSON (ex: 'Figura_1.png' ou 'Figura_100.png')
        nome_chave_json = f"Figura_{sufixo_figura}.png"
        det_id_procurado = f"Figura_{sufixo_figura}#{id_figura}"

        if nome_chave_json in data_dict:
            lista_anomalias = data_dict[nome_chave_json]
            for item in lista_anomalias:
                # Compara o det_id (ex: 'Figura_1#0')
                if item.get("det_id") == det_id_procurado:
                    contornos = item.get("contornos_2d", [])
                    if contornos:
                        # Converte a lista de coordenadas [x, y] para array NumPy int32
                        return np.array(contornos, dtype=np.int32)

        return None
    except Exception as e:
        print(f"Erro ao ler coordenadas do JSON: {e}")
        return None


# =====================================================================
# 2. FUNÇÃO PARA DESENHAR SOBRE A ÁREA E ADICIONAR A SETA
# =====================================================================
def desenhar_seta_com_centroide(caminho_imagem, cx, cy, angulo_pred_deg, poligono_area=None, caminho_salvar=None):
    img = cv2.imread(caminho_imagem)
    if img is None:
        print(f"Erro ao carregar a imagem: {caminho_imagem}")
        return

    if len(img.shape) == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

    # --- 1. Desenhar a Área Pintada (Se encontrada no JSON) ---
    if poligono_area is not None:
        overlay = img.copy()
        # Pinta o preenchimento da área danificada (Amarelo/Ciano BGR)
        cv2.fillPoly(overlay, [poligono_area], (255, 255, 0))
        # Desenha a borda do polígono em Laranja/Vermelho
        cv2.polylines(overlay, [poligono_area], True, (255, 100, 0), 2)

        # Aplica a transparência (40% de preenchimento + 60% imagem original)
        alfa = 0.4
        cv2.addWeighted(overlay, alfa, img, 1 - alfa, 0, dst=img)

    # --- 2. Calcular a Posição da Seta ---
    cX = int(round(cx))
    cY = int(round(cy))

    # Converter o ângulo previsto para o plano do OpenCV (Y cresce para baixo)
    angulo_rad = math.radians(angulo_pred_deg)
    comprimento_seta = 120  # Ajuste o tamanho da seta conforme necessário

    fim_X = int(cX + comprimento_seta * math.cos(angulo_rad))
    fim_Y = int(cY - comprimento_seta * math.sin(angulo_rad))

    # --- 3. Desenhar Seta e Centróide ---
    cor_seta = (0, 0, 255)  # Vermelho
    cor_centro = (0, 255, 0)  # Verde

    # Desenha a seta apontando na direção da propagação
    cv2.arrowedLine(img, (cX, cY), (fim_X, fim_Y), cor_seta, 4, tipLength=0.25)
    # Desenha o ponto central
    cv2.circle(img, (cX, cY), 8, cor_centro, -1)

    # --- 4. Adicionar Legenda de Texto ---
    texto = f"Pred: {angulo_pred_deg:.1f} deg"
    posicao_texto = (cX - 80, cY - 25)
    fonte = cv2.FONT_HERSHEY_SIMPLEX
    escala_fonte = 0.8

    # Contorno preto e texto branco para alta legibilidade
    cv2.putText(img, texto, posicao_texto, fonte, escala_fonte, (0, 0, 0), 5, cv2.LINE_AA)
    cv2.putText(img, texto, posicao_texto, fonte, escala_fonte, (255, 255, 255), 2, cv2.LINE_AA)

    # --- 5. Salvar ou Exibir ---
    if caminho_salvar:
        os.makedirs(os.path.dirname(caminho_salvar), exist_ok=True)
        cv2.imwrite(caminho_salvar, img)
    else:
        cv2.imshow("Predicao de Orientacao", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


# =====================================================================
# 3. SCRIPT PRINCIPAL
# =====================================================================
if __name__ == "__main__":

    # 1. Carregar o modelo treinado
    print("Carregando o modelo...")
    pacote = joblib.load("model/orientation_model.pkl")
    best_model = pacote["model"]
    metadata = pacote.get("metadata", {})
    print(f"Modelo carregado! Metadados: {metadata}")

    # 2. Carregar o CSV de testes
    df_test = pd.read_csv("dataset/Coords_data_test.csv")

    # 3. Preparar as features para o modelo
    colunas_features = df_test.drop(columns=['sin_2theta', 'cos_2theta']).columns
    X_test = df_test[colunas_features]

    # 4. Predição matemática do ângulo
    print("Executando predições...")
    y_pred = best_model.predict(X_test)

    sin_pred = y_pred[:, 0]
    cos_pred = y_pred[:, 1]

    angle_theta = np.arctan2(sin_pred, cos_pred)
    theta = 0.5 * angle_theta
    y_pred_angle = np.degrees(theta) % 180

    df_test['angulo_predito'] = y_pred_angle

    # 5. Configurações de caminhos
    pasta_imagens_originais = "previews_degradacao_temporal/metricas_anomalias_faces_malha_degradacao_t20_10a_00m/overlay"
    pasta_resultados = "result_image"
    caminho_json_coordenadas = "dataset/anotacoes_areas.json"

    print("Gerando imagens anotadas...")

    # 6. Iterar sobre os danos
    for idx, row in df_test.iterrows():
        sufixo_figura = int(row['Figura_name'])
        id_figura = int(row['ID_Figura'])

        # Definição do nome do arquivo físico
        nome_arquivo_imagem = f"figura_{sufixo_figura}_overlay.png"

        caminho_entrada = os.path.join(pasta_imagens_originais, nome_arquivo_imagem)
        caminho_saida = os.path.join(pasta_resultados, f"pred_{nome_arquivo_imagem}")

        cx_real = row['centroid_x']
        cy_real = row['centroid_y']
        angulo_previsto = row['angulo_predito']

        # Extrair o polígono correto no JSON
        poligono_area = obter_poligono_do_json(
            caminho_json=caminho_json_coordenadas,
            sufixo_figura=sufixo_figura,
            id_figura=id_figura
        )

        if poligono_area is None:
            print(f"Aviso: Polígono não encontrado para Figura_{sufixo_figura}#{id_figura}")

        if os.path.exists(caminho_entrada):
            desenhar_seta_com_centroide(
                caminho_imagem=caminho_entrada,
                cx=cx_real,
                cy=cy_real,
                angulo_pred_deg=angulo_previsto,
                poligono_area=poligono_area,
                caminho_salvar=caminho_saida
            )
        else:
            print(f"Aviso: Imagem não encontrada em '{caminho_entrada}'")

    print(f"Processo concluído! Imagens salvas em: '{pasta_resultados}'")