# API_Pessoal_Ceasa

Biblioteca Python pessoal para puxar séries de CSVs guardados no Dropbox, no estilo `yfinance`. Sem servidor e sem login: acessa o Dropbox direto, com credenciais de um app próprio.

> Projeto de uso pessoal. O repositório traz só a lógica; credenciais, pasta e dados não estão incluídos.

## Instalação

```
pip install -e .
```

Requer Python 3.9+, `dropbox` e `pandas`.

## Configuração

Edite `ceasa/segredos.py` (no repositório ele está vazio):

```python
DROPBOX_APP_KEY = ""
DROPBOX_APP_SECRET = ""
DROPBOX_REFRESH_TOKEN = ""
PASTA_DROPBOX = ""          # pasta do Dropbox com os CSVs

COLUNA_DATA = None          # None = coluna chamada "data"

CAMPOS_PADRAO = ()          # colunas devolvidas por padrão
CAMPOS_NUMERICOS = ()       # colunas convertidas para número
```

1. Crie um app em dropbox.com/developers com acesso **Full Dropbox**.
2. Na aba **Permissions**, marque `files.metadata.read` e `files.content.read` e clique em **Submit**.
3. Preencha App key e App secret em `segredos.py`.
4. Gere o refresh token (uma vez só) e cole em `segredos.py`:

```python
import ceasa as cs
cs.dropbox_token()
```

Nunca publique o `segredos.py` preenchido.

## Uso

```python
import ceasa as cs

print(cs.search("trecho do nome"))

df = cs.download("nome do arquivo", "01/01/2023", "30/06/2025")
df = cs.download("nome do arquivo", "01/01/2023", "30/06/2025", campos=["coluna_a", "coluna_b"])
df = cs.Ticker("nome do arquivo").history("01/01/2023", "30/06/2025")
```

- `cs.download(ticker, start, end, campos=None)`: DataFrame com índice `data`, ordenado. Datas em `d/m/a` (ou `date`), ambas inclusivas.
- `cs.search(q="")`: lista os arquivos da pasta, filtrando por trecho. Não baixa nada.
- `ticker` aceita o nome completo ou um trecho único (ignora acentos, maiúsculas e pontuação).
- `df.attrs["produto"]` guarda o nome do arquivo resolvido.

## Erros

- `cs.CeasaErro`: arquivo não encontrado ou ambíguo (lista os candidatos), coluna inexistente ou falha no Dropbox.
- `ValueError`: data fora do formato `d/m/a` ou `start` depois de `end`.

## Cache

Os CSVs baixados ficam em `~/.ceasa_cache` e são baixados de novo só quando o arquivo muda no Dropbox. A lista de arquivos é carregada uma vez por sessão.

## Estrutura

```
pyproject.toml
ceasa/
├─ __init__.py
├─ api.py            download, search, Ticker, dropbox_token
├─ consulta.py       busca por nome, datas, números e recorte
├─ dropbox_repo.py   acesso ao Dropbox e cache em disco
├─ erros.py          CeasaErro
└─ segredos.py       credenciais e configuração (vazio no repositório)
```
