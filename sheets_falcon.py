"""Guardar as visitas do Falcon numa planilha do Google Sheets.

Usa um Apps Script publicado como aplicativo da web, sem chave de
conta de serviço. Nos Secrets do Streamlit Cloud vão duas coisas:

    FALCON_SHEETS_URL = "https://script.google.com/macros/s/.../exec"
    FALCON_SHEETS_TOKEN = "a-senha-que-voce-inventou"

Uso no falconxl.py:
    from sheets_falcon import carregar_visitas, salvar_visita

    tabela = carregar_visitas(colunas)
    salvar_visita(nova_visita)

Esta versão mostra sozinha, na barra lateral, se a visita gravou
na planilha ou não — sem precisar mexer no falconxl.py para testar.
"""

import json
import urllib.parse
import urllib.request

import pandas as pd
import streamlit as st


def _endereco():
    url = st.secrets["https://script.google.com/macros/s/AKfycbyq1ZTo7tPP978cYdu5q2XG54KJoIf07OIAN6a_x_wGWXqtaoPE3nzJlsMjiS7cAqoaiw/exec"
AKfycbyq1ZTo7tPP978cYdu5q2XG54KJoIf07OIAN6a_x_wGWXqtaoPE3nzJlsMjiS7cAqoaiw"]
    token = st.secrets["1998@598421#2026"]
    return f"{url}?token={urllib.parse.quote(str(token))}"


def carregar_visitas(colunas):
    """Devolve as visitas como DataFrame, com as colunas do programa."""
    with urllib.request.urlopen(_endereco(), timeout=30) as resposta:
        texto = resposta.read().decode("utf-8")
    if texto.strip() == "não autorizado":
        st.sidebar.error(
            "Planilha recusou a leitura: a senha dos Secrets do Streamlit "
            "está diferente da senha dentro do Apps Script."
        )
        return pd.DataFrame(columns=colunas)
    valores = json.loads(texto)
    if not valores or not valores[0]:
        return pd.DataFrame(columns=colunas)
    cabecalho, linhas = valores[0], valores[1:]
    tabela = pd.DataFrame(linhas, columns=cabecalho)
    return tabela.reindex(columns=colunas, fill_value="")


def salvar_visita(nova_visita):
    """Acrescenta uma visita no fim da planilha e avisa o resultado."""
    linha = [str(valor) if valor is not None else "" for valor in nova_visita]
    dados = json.dumps(linha).encode("utf-8")
    pedido = urllib.request.Request(
        _endereco(), data=dados, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(pedido, timeout=30) as resposta:
            resultado = resposta.read().decode("utf-8").strip()
    except Exception as erro:
        st.sidebar.error(f"Não gravou na planilha: {erro}")
        return str(erro)
    if resultado == "ok":
        st.sidebar.success("Visita gravada na planilha Falcon Visitas ✓")
    elif resultado == "não autorizado":
        st.sidebar.error(
            "Não gravou: a senha dos Secrets do Streamlit está diferente "
            "da senha dentro do Apps Script."
        )
    else:
        st.sidebar.error(f"Resposta inesperada da planilha: {resultado}")
    return resultado
