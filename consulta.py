import difflib
import re
import unicodedata

import pandas as pd

from . import segredos
from .erros import CeasaErro

PRECOS = tuple(segredos.CAMPOS_PADRAO)
NUMERICAS = tuple(segredos.CAMPOS_NUMERICOS)


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", texto.lower()).strip()


def achar_produto(nome, arquivos):
    alvo = normalizar(nome)
    mapa = {stem: normalizar(stem) for stem in arquivos}

    exatos = [s for s, n in mapa.items() if n == alvo]
    if len(exatos) == 1:
        return exatos[0]

    tokens = alvo.split()
    candidatos = [s for s, n in mapa.items() if tokens and all(t in n for t in tokens)]
    if len(candidatos) == 1:
        return candidatos[0]
    if len(candidatos) > 1:
        raise CeasaErro("Nome ambíguo. Candidatos:\n  " + "\n  ".join(sorted(candidatos)[:30]))

    parecidos = difflib.get_close_matches(alvo, list(mapa.values()), n=5, cutoff=0.4)
    sugestoes = sorted(s for s, n in mapa.items() if n in parecidos)
    dica = ("\nSugestões:\n  " + "\n  ".join(sugestoes)) if sugestoes else ""
    raise CeasaErro(f"Produto '{nome}' não encontrado.{dica}")


def coluna_data(df):
    nome = segredos.COLUNA_DATA or "data"
    if nome not in df.columns:
        raise CeasaErro(f"Coluna de data '{nome}' não existe. Colunas do CSV: {list(df.columns)}")
    return nome


def _converter_datas(serie):
    validas = serie.dropna()
    amostra = str(validas.iloc[0]) if len(validas) else ""
    iso = bool(re.match(r"^\d{4}-\d{2}-\d{2}", amostra))
    return pd.to_datetime(serie, errors="coerce", dayfirst=not iso)


def _para_numero(serie):
    if pd.api.types.is_numeric_dtype(serie):
        return serie
    texto = serie.astype(str).str.strip()
    com_virgula = texto.str.contains(",", regex=False)
    convertido = texto.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(texto.where(~com_virgula, convertido), errors="coerce")


def recortar(df, inicio, fim, campos):
    col_data = coluna_data(df)
    inexistentes = [c for c in campos if c not in df.columns]
    if inexistentes:
        raise CeasaErro(f"Colunas inexistentes: {inexistentes}. Colunas do CSV: {list(df.columns)}")

    saida = pd.DataFrame({"data": _converter_datas(df[col_data])})
    for campo in campos:
        if campo == col_data:
            continue
        serie = df[campo]
        saida[campo] = _para_numero(serie) if campo in NUMERICAS else serie

    saida = saida.dropna(subset=["data"])
    saida = saida[(saida["data"] >= pd.Timestamp(inicio)) & (saida["data"] <= pd.Timestamp(fim))]
    return saida.sort_values("data").set_index("data")