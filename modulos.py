import importlib.util
from pathlib import Path


PASTA_MODULOS = Path(__file__).resolve().parent / "modulos"


def carregar_plugin(caminho_arquivo):
    nome_modulo = f"plugin_{caminho_arquivo.stem}"
    spec = importlib.util.spec_from_file_location(nome_modulo, caminho_arquivo)

    if spec is None or spec.loader is None:
        raise ImportError(f"Nao foi possivel carregar o plugin {caminho_arquivo.name}.")

    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def carregar_modulos():
    modulos_disponiveis = {}
    plugins_carregados = []

    for arquivo in PASTA_MODULOS.glob("*.py"):
        if arquivo.stem.startswith("_"):
            continue

        modulo = carregar_plugin(arquivo)

        if not hasattr(modulo, "NOME_AMIGAVEL"):
            raise AttributeError(f"O plugin {arquivo.name} nao define NOME_AMIGAVEL.")

        if not hasattr(modulo, "processar"):
            raise AttributeError(f"O plugin {arquivo.name} nao define processar().")

        if not hasattr(modulo, "obter_configuracoes"):
            def obter_configuracoes(_imagem_pil, configuracoes=getattr(modulo, "CONFIGURACOES", [])):
                return configuracoes
        else:
            obter_configuracoes = modulo.obter_configuracoes

        plugins_carregados.append(
            (
                modulo.NOME_AMIGAVEL,
                arquivo.stem,
                {
                    "id": arquivo.stem,
                    "processar": modulo.processar,
                    "obter_configuracoes": obter_configuracoes,
                    "requer_segunda_imagem": getattr(modulo, "REQUER_SEGUNDA_IMAGEM", False),
                    "descricao": getattr(modulo, "DESCRICAO", ""),
                },
            )
        )

    for nome_amigavel, arquivo_stem, plugin in sorted(plugins_carregados, key=lambda item: (item[0], item[1])):
        if nome_amigavel in modulos_disponiveis:
            raise ValueError(
                f"Nome amigavel duplicado detectado: {nome_amigavel!r} no modulo {arquivo_stem}."
            )

        modulos_disponiveis[nome_amigavel] = plugin

    return modulos_disponiveis


MODULOS_DISPONIVEIS = carregar_modulos()
