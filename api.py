from datetime import date, datetime

from . import consulta, dropbox_repo, segredos
from .erros import CeasaErro

CAMPOS = consulta.PRECOS


def _data(valor):
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    try:
        return datetime.strptime(str(valor).strip(), "%d/%m/%Y").date()
    except ValueError:
        raise ValueError(f"Data inválida '{valor}': use d/m/a, ex.: 31/12/2025")


def download(ticker, start, end, campos=None):
    inicio = _data(start)
    fim = _data(end)
    if inicio > fim:
        raise ValueError("start deve ser anterior a end")

    escolhidos = list(campos) if campos else list(CAMPOS)

    arquivos = dropbox_repo.listar()
    try:
        stem = consulta.achar_produto(ticker, arquivos)
    except CeasaErro:
        arquivos = dropbox_repo.listar(forcar=True)
        stem = consulta.achar_produto(ticker, arquivos)

    df = dropbox_repo.carregar(arquivos[stem])
    resultado = consulta.recortar(df, inicio, fim, escolhidos)
    resultado.attrs["produto"] = stem
    return resultado


def search(q=""):
    nomes = sorted(dropbox_repo.listar(forcar=True))
    tokens = consulta.normalizar(q).split()
    if tokens:
        nomes = [n for n in nomes if all(t in consulta.normalizar(n) for t in tokens)]
    return nomes


class Ticker:
    def __init__(self, nome):
        self.nome = nome

    def history(self, start, end, campos=None):
        return download(self.nome, start, end, campos)


def dropbox_token():
    from dropbox import DropboxOAuth2FlowNoRedirect

    fluxo = DropboxOAuth2FlowNoRedirect(
        segredos.DROPBOX_APP_KEY, segredos.DROPBOX_APP_SECRET, token_access_type="offline"
    )
    print("Abra e autorize:", fluxo.start())
    codigo = input("Cole o código: ").strip()
    resultado = fluxo.finish(codigo)
    print("DROPBOX_REFRESH_TOKEN =", resultado.refresh_token)