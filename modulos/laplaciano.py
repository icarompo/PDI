import numpy as np
from PIL import Image

NOME_AMIGAVEL = "06: Filtragem Espacial (Laplaciano)"

def processar(imagem_pil, configuracao=None, imagem_auxiliar=None):
    matriz = np.array(imagem_pil.convert("L"), dtype=np.float32)
    alt, larg = matriz.shape
    
    mascaras = {
        "M1": np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]]),
        "M2": np.array([[0, -1, 0], [-1, 4, -1], [0, -1, 0]]),
        "M3": np.array([[1, 1, 1], [1, -8, 1], [1, 1, 1]]),
        "M4": np.array([[-1, -1, -1], [-1, 8, -1], [-1, -1, -1]])
    }
    
    pad = np.pad(matriz, pad_width=1, mode='edge')
    resultados_finais = []

    for nome, m in mascaras.items():
        temp_result = np.zeros((alt, larg), dtype=np.float32)
        
        for i in range(alt):
            for j in range(larg):
                vizinhanca = pad[i:i+3, j:j+3]
                soma = 0
                for r in range(3):
                    for c in range(3):
                        soma += vizinhanca[r, c] * m[r, c]
                temp_result[i, j] = soma
        
        min_val = np.min(temp_result)
        max_val = np.max(temp_result)
        if max_val - min_val > 0:
            escalonada = (temp_result - min_val) * (255.0 / (max_val - min_val))
        else:
            escalonada = temp_result
            
        resultados_finais.append(escalonada.astype(np.uint8))

    img_combinada = np.hstack(resultados_finais)
    
    return Image.fromarray(img_combinada), "laplaciano_comparativo"
