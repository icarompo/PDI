import numpy as np
from PIL import Image

NOME_AMIGAVEL = "04: Transformação de Intensidade (Negativo)"

def processar(imagem_pil, configuracao=None, imagem_auxiliar=None):
    matriz = np.array(imagem_pil.convert("L"))

    altura, largura = matriz.shape

    resultado = np.zeros((altura, largura), dtype=np.uint8)

    L = 256  # Nível máximo de cinza

    for linha in range(altura):
        for coluna in range(largura):
            resultado[linha, coluna] = (L - 1) - matriz[linha, coluna]

    return Image.fromarray(resultado), "negativo"
