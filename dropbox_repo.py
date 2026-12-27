import hashlib
from pathlib import Path

import dropbox
import pandas as pd

from . import segredos
from .erros import CeasaErro

PASTA_CACHE = Path.home() / ".ceasa_cache"

_cliente = None
_lista = None
_memoria = {}


def _dbx():
    global _cliente
    if _cliente is None:
        _cliente = dropbox.Dropbox(
            oauth2_refresh_token=segredos.DROPBOX_REFRESH_TOKEN,
            app_key=segredos.DROPBOX_APP_KEY,
            app_secret=segredos.DROPBOX_APP_SECRET,
        )
    return _cliente


def listar(forcar=False):
    global _lista
    if _lista is not None and not forcar:
        return _lista
    try:
        arquivos = {}
        res = _dbx().files_list_folder(segredos.PASTA_DROPBOX)
        while True:
            for e in res.entries:
                if isinstance(e, dropbox.files.FileMetadata) and e.name.lower().endswith(".csv"):
                    arquivos[Path(e.name).stem] = {"path": e.path_lower, "rev": e.rev}
            if not res.has_more:
                break
            res = _dbx().files_list_folder_continue(res.cursor)
    except dropbox.exceptions.DropboxException as erro:
        raise CeasaErro(f"Falha ao listar a pasta do Dropbox: {erro}")
    _lista = arquivos
    return arquivos


def carregar(info):
    chave = (info["path"], info["rev"])
    if chave in _memoria:
        return _memoria[chave]

    PASTA_CACHE.mkdir(parents=True, exist_ok=True)
    nome = hashlib.sha1(info["path"].encode()).hexdigest()[:16] + "_" + info["rev"] + ".csv"
    arquivo = PASTA_CACHE / nome

    if arquivo.exists():
        bruto = arquivo.read_bytes()
    else:
        try:
            _, resposta = _dbx().files_download(info["path"])
        except dropbox.exceptions.DropboxException as erro:
            raise CeasaErro(f"Falha ao baixar {info['path']}: {erro}")
        bruto = resposta.content
        for antigo in PASTA_CACHE.glob(nome.split("_")[0] + "_*.csv"):
            antigo.unlink()
        arquivo.write_bytes(bruto)

    try:
        texto = bruto.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = bruto.decode("latin-1")

    import io

    df = pd.read_csv(io.StringIO(texto), sep=None, engine="python")
    _memoria[chave] = df
    return df