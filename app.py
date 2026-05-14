from datetime import datetime
from pathlib import Path

import streamlit as st
from PIL import Image

import modulos


PASTA_RESULTADOS = Path(__file__).resolve().parent / "resultados"


def salvar_resultado(imagem_processada, nome_arquivo_original, sufixo):
    PASTA_RESULTADOS.mkdir(exist_ok=True)

    nome_base = Path(nome_arquivo_original).stem
    extensao = Path(nome_arquivo_original).suffix.lower() or ".png"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    caminho_saida = PASTA_RESULTADOS / f"{nome_base}_{sufixo}_{timestamp}{extensao}"

    imagem_processada.save(caminho_saida)
    return caminho_saida


def renderizar_campo(campo, prefixo):
    nome = campo["nome"]
    label = campo["label"]
    tipo = campo["tipo"]
    chave = f"{prefixo}_{nome}"

    if tipo == "select":
        opcoes = campo["opcoes"]
        valor_padrao = campo.get("valor_padrao", opcoes[0])
        indice = opcoes.index(valor_padrao) if valor_padrao in opcoes else 0
        return st.sidebar.selectbox(label, opcoes, index=indice, key=chave)

    if tipo == "number":
        parametros = {
            "label": label,
            "value": campo.get("valor_padrao", campo.get("min_value", 0)),
            "step": campo.get("step", 1),
            "key": chave,
        }

        if "min_value" in campo:
            parametros["min_value"] = campo["min_value"]

        if "max_value" in campo:
            parametros["max_value"] = campo["max_value"]

        return st.sidebar.number_input(**parametros)

    if tipo == "slider":
        parametros = {
            "label": label,
            "value": campo.get("valor_padrao", campo.get("min_value", 0)),
            "step": campo.get("step", 1),
            "key": chave,
        }

        if "min_value" in campo:
            parametros["min_value"] = campo["min_value"]

        if "max_value" in campo:
            parametros["max_value"] = campo["max_value"]

        return st.sidebar.slider(**parametros)

    raise ValueError(f"Tipo de campo nao suportado: {tipo}")


def renderizar_configuracoes(plugin, imagem_pil):
    configuracao = {}
    campos = plugin["obter_configuracoes"](imagem_pil)

    if not campos:
        return configuracao

    st.sidebar.markdown("### Parametros")

    for campo in campos:
        configuracao[campo["nome"]] = renderizar_campo(campo, plugin["id"])

    return configuracao


def carregar_imagem(upload):
    return Image.open(upload).copy()


st.set_page_config(page_title="UFT PDI - Fluxo A", layout="wide")
st.title("Sistema de Processamento Digital de Imagens")

opcoes = list(modulos.MODULOS_DISPONIVEIS.keys())
modulo_selecionado = st.sidebar.selectbox("Selecione o processamento:", opcoes)
plugin = modulos.MODULOS_DISPONIVEIS[modulo_selecionado]

arquivo = st.file_uploader("Selecione a imagem para o Fluxo A", type=["jpg", "jpeg", "png"])

if arquivo:
    img_orig = carregar_imagem(arquivo)
    configuracao = renderizar_configuracoes(plugin, img_orig)
    arquivo_auxiliar = None
    img_auxiliar = None

    if plugin["requer_segunda_imagem"]:
        st.markdown("### Segunda imagem")
        arquivo_auxiliar = st.file_uploader(
            "Selecione a segunda imagem:",
            type=["jpg", "jpeg", "png"],
            key=f"{plugin['id']}_auxiliar",
        )

        if arquivo_auxiliar:
            img_auxiliar = carregar_imagem(arquivo_auxiliar)

    if img_auxiliar:
        col1, col2, col3 = st.columns(3)
    else:
        col1, col3 = st.columns(2)
        col2 = None

    with col1:
        st.subheader("Pre-visualizacao Original")
        st.image(img_orig, use_container_width=True)

    if col2 and img_auxiliar:
        with col2:
            st.subheader("Pre-visualizacao Auxiliar")
            st.image(img_auxiliar, use_container_width=True)

    if plugin["requer_segunda_imagem"] and not img_auxiliar:
        st.info("Este processamento requer o envio de uma segunda imagem.")

    if st.button(
        f"Executar {modulo_selecionado}",
        disabled=plugin["requer_segunda_imagem"] and img_auxiliar is None,
    ):
        try:
            img_proc, sufixo = plugin["processar"](
                img_orig,
                configuracao=configuracao,
                imagem_auxiliar=img_auxiliar,
            )
        except ValueError as erro:
            st.error(str(erro))
        else:
            caminho_saida = salvar_resultado(img_proc, arquivo.name, sufixo)

            with col3:
                st.subheader(f"Resultado: {modulo_selecionado}")
                st.image(img_proc, use_container_width=True)
                st.success(f"Salvo em: {caminho_saida}")
