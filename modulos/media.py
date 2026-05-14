import numpy as np
from PIL import Image

NOME_AMIGAVEL = "05: Filtragem Espacial (Média)"

def processar(imagem_pil, configuracao=None, imagem_auxiliar=None):
    matriz = np.array(imagem_pil.convert("L"), dtype=np.float32)

    alt, larg = matriz.shape
    
    pad = np.pad(matriz, pad_width=1, mode='edge')
    
    resultado = np.zeros((alt, larg), dtype=np.uint8)

    for i in range(alt):
        for j in range(larg):
            vizinhanca = pad[i:i+3, j:j+3]
            soma = 0
            for linha_v in range(3):
                for col_v in range(3):
                    soma += vizinhanca[linha_v, col_v]
            
            resultado[i, j] = int(soma / 9)

    return Image.fromarray(resultado), "media_3x3"
