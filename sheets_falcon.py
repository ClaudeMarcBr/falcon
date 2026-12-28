"""Guardar as visitas do Falcon numa planilha do Google Sheets.

Usa um Apps Script publicado como aplicativo da web, sem chave de
conta de serviço. Nos Secrets do Streamlit Cloud vão duas coisas:

    FALCON_SHEETS_URL = "https://script.google.com/macros/s/.../exec"
    FALCON_SHEETS_TOKEN = "a mesma senha longa do Apps Script"

Uso no falconxl.py:
    from sheets_falcon import carregar_visitas, salvar_visita

    tabela = carregar_visitas(colunas)
    salvar_visita(nova_visita)
"""

import json
import urllib.parse
import urllib.request

import pandas as pd
import streamlit as st


def _endereco():
    url = st.secrets["AKfycbyq1ZTo7tPP978cYdu5q2XG54KJoIf07OIAN6a_x_wGWXqtaoPE3nzJlsMjiS7cAqoaiw"]
    token = urllib.parse.quote(st.secrets["1998@598421#2026"])
    return f"{url}?token={token}"


def carregar_visitas(colunas):
    """Devolve as visitas como DataFrame, com as colunas do programa."""
    with urllib.request.urlopen(_endereco(), timeout=30) as resposta:
        valores = json.loads(resposta.read().decode("utf-8"))
    if not valores:
        return pd.DataFrame(columns=colunas)
    cabecalho, linhas = valores[0], valores[1:]
    tabela = pd.DataFrame(linhas, columns=cabecalho)
    return tabela.reindex(columns=colunas, fill_value="")


def salvar_visita(nova_visita):
    """Acrescenta uma visita no fim da planilha."""
    linha = [str(valor) if valor is not None else "" for valor in nova_visita]
    dados = json.dumps(linha).encode("utf-8")
    pedido = urllib.request.Request(
        _endereco(), data=dados, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        return resposta.read().decode("utf-8")
