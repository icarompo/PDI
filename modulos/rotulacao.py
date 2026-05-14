import numpy as np

from pdi_utils import clamp_8bits, matriz_para_imagem


NOME_AMIGAVEL = "02: Rotulação de Componentes"
DESCRICAO = "Rotulacao manual de componentes conexos em imagem binaria."

CONFIGURACOES = [
    {
        "nome": "conectividade",
        "label": "Conectividade",
        "tipo": "select",
        "opcoes": ["4", "8"],
        "valor_padrao": "8",
    },
    {
        "nome": "limiar",
        "label": "Limiar para binarizacao",
        "tipo": "slider",
        "min_value": 0,
        "max_value": 255,
        "valor_padrao": 127,
        "step": 1,
    },
]


def binarizar_manual(imagem_pil, limiar):
    matriz = np.array(imagem_pil.convert("L"), dtype=np.uint8)
    altura, largura = matriz.shape

    binaria = np.zeros((altura, largura), dtype=np.uint8)

    for linha in range(altura):
        for coluna in range(largura):
            if matriz[linha, coluna] > limiar:
                binaria[linha, coluna] = 255

    return binaria


def obter_vizinhos(linha, coluna, conectividade):
    if conectividade == 4:
        return [
            (linha - 1, coluna),
            (linha + 1, coluna),
            (linha, coluna - 1),
            (linha, coluna + 1),
        ]

    return [
        (linha - 1, coluna),
        (linha + 1, coluna),
        (linha, coluna - 1),
        (linha, coluna + 1),
        (linha - 1, coluna - 1),
        (linha - 1, coluna + 1),
        (linha + 1, coluna - 1),
        (linha + 1, coluna + 1),
    ]


def rotular_componentes(binaria, conectividade):
    altura, largura = binaria.shape

    rotulos = np.zeros((altura, largura), dtype=np.int32)

    rotulo_atual = 0

    for linha in range(altura):
        for coluna in range(largura):
            if binaria[linha, coluna] == 0 or rotulos[linha, coluna] != 0:
                continue

            rotulo_atual += 1

            pilha = [(linha, coluna)]
            rotulos[linha, coluna] = rotulo_atual

            while pilha:
                linha_atual, coluna_atual = pilha.pop()

                for vizinho_linha, vizinho_coluna in obter_vizinhos(
                    linha_atual,
                    coluna_atual,
                    conectividade,
                ):
                    if 0 <= vizinho_linha < altura and 0 <= vizinho_coluna < largura:
                        if binaria[vizinho_linha, vizinho_coluna] != 0 and rotulos[vizinho_linha, vizinho_coluna] == 0:
                            rotulos[vizinho_linha, vizinho_coluna] = rotulo_atual

                            pilha.append((vizinho_linha, vizinho_coluna))

    return rotulos, rotulo_atual

def mapear_intensidades(rotulos, quantidade_rotulos):
    altura, largura = rotulos.shape

    resultado = np.zeros((altura, largura), dtype=np.uint8)

    if quantidade_rotulos == 0:
        return resultado

    for linha in range(altura):
        for coluna in range(largura):
            rotulo = rotulos[linha, coluna]

            if rotulo == 0:
                continue

            if quantidade_rotulos == 1:
                intensidade = 255
            else:
                intensidade = 30 + ((rotulo - 1) * 225) // (quantidade_rotulos - 1)

            resultado[linha, coluna] = clamp_8bits(intensidade)

    return resultado


def processar(imagem_pil, configuracao=None, imagem_auxiliar=None):
    if configuracao is None:
        configuracao = {}

    limiar = int(configuracao.get("limiar", 127))
    conectividade = int(configuracao.get("conectividade", "8"))

    binaria = binarizar_manual(imagem_pil, limiar)

    rotulos, quantidade_rotulos = rotular_componentes(binaria, conectividade)

    visualizacao = mapear_intensidades(rotulos, quantidade_rotulos)

    return matriz_para_imagem(visualizacao, "L"), f"rotulacao_c{conectividade}"
