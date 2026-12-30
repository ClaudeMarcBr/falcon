#Copyright (c) 10/2026 Claude Païssé
#Programa experimental de entrada de ronda para Daniel da Falcon
# Passo a passo do projeto
    # Passo 1: Criar a tela do sistema
    # Passo 2: Criar o formulário de cadastro de visitas
    # Passo 3: Salvar a a visita na base de dados
    # Passo 4: Mostrar a base de dados na tela
    # Passo 5: Criar o dashboard com os gráficos
    # Incluir controle de acesso para que apenas supervisores possam cadastrar visitas

#requerimentos do sistema
# carregar comandos do MAC
import os
#determinar o sistema operacional para carregar comandos específicos
import platform
so = platform.system()
# carregar comandos do Streamlit para deploy
import streamlit as st
from streamlit_geolocation import streamlit_geolocation
# carregar comandos do Pandas para manipulação de dados
import pandas as pd
# carregar comandos do Plotly para gráficos
import plotly.express as px
#importar o streamlit_geolocation para capturar a geolocalização do usuário
from streamlit_geolocation import streamlit_geolocation
# carregar a localidade brasileira para ordenação correta de strings
import locale
# importar para gerar onda senoidal para o bip sonoro
import base64
import io
import math
import struct
import wave
#importar funções para Google Sheets
from sheets_falcon import carregar_visitas, salvar_visita
# configurar o jogo de caracteres para português do Brasil
try:
    locale.setlocale(locale.LC_COLLATE, "pt_BR.UTF-8")
except locale.Error:
    locale.setlocale(locale.LC_COLLATE, "C")

from streamlit_js_eval import get_geolocation

#Passo 1: montar a tela do sistema com o logo da Falcon e o título do sistema
st.image("Logo_Falcon.png", width=250)

st.write("## Sistema de Visitas de supervisão da Falcon")
# st.markdown(
#     '<h4 style="margin-left: 40px;">by Claude Païssé  © 2026',
#     unsafe_allow_html=True
# )

# Passo 2: Criar o formulário de cadastro e, se aruivo não existe, criar um arquivo csv com as colunas
from openpyxl import load_workbook
arquivo = "visitas.xlsx"
colunas = ["Data",
          "Hora",
           "Supervisor",
           "Condominio",
           "Colaborador1",
           "Funcao1",
           "ObsColaborador1",
           "Colaborador2",
           "Funcao2",
           "ObsColaborador2",
           "Observacoes",
           "Limpeza",
           "LimpezaProduto",
           "LimpezaCronograma",
           "LimpezaCondominio",
           "LimpezaPortaria",
           "Uniforme",
           "FolhaPonto",
           "Cracha",
           "Pendencias",
           "UniformeCondicoes",
           "BarbaFeita",
           "geoloc_ini",
           "hora_fim",
           "geoloc_fim",
           "duração"
]

#Verificar se o arquivo existe, se não existir criar um arquivo csv com as colunas
# if os.path.exists(arquivo):
#     tabela = pd.read_excel(arquivo)
#     print("Arquivo existente carregado.")
# else:
#     tabela = pd.DataFrame(columns=colunas)
#     tabela.to_excel(arquivo, index=False)
#     print("Arquivo criado com uma tabela vazia.")
# from openpyxl import load_workbook

# wb = load_workbook(arquivo)
# ws = wb.active
# # formatar a coluna B (Data) corretamente no Excel para exibir apenas a data, ignorando a hora
# for celula in ws["A"][1:]:  
#     celula.number_format = "dd/mm/yyyy"
# # formatar a coluna B (Hora) corretamente no Excel para exibir apenas hora e minuto, ignorando segundos
# for celula in ws["B"][1:]:  
#     celula.number_format = "hh:mm"
# wb.save(arquivo)
# print(tabela)


tabela = carregar_visitas(colunas)


# incialzar atributos e carregar banco de dados
valores_iniciais = {
    "supervisor": "Selecione o supervisor",
    "condo": "Selecione o condomínio",
    "colaborador1": "Selecione o colaborador",
    "funcao1": "Selecione a função",
    "obscolab1": None,
    "colaborador2": "Selecione o colaborador",
    "funcao2": "Selecione a função",
    "obscolab2": None,
    "obs": None,
    "limpeza": False,
    "limpezaproduto": False,
    "limpezacronograma": False,
    "limpezacondominio": False,
    "limpezaportaria": False,
    "uniforme": False,
    "folhaponto": False,
    "cracha": False,
    "pendencias": False,
    "uniformecondicoes": False,
    "barbafeita": False,
}

for chave, valor in valores_iniciais.items():
    if chave not in st.session_state:
        st.session_state[chave] = valor
#tabela = pd.read_excel("visitas.xlsx")

#permitir entrada das informações do formulário de cadastro de visitas na barra lateral
#colunas: Data,Hora,Supervisor,Condomninio,Funcionario,Observacoes,LimpezaProduto,LimpezaCronograma,LimpezaCondominio(ronda),LimpezaPortaria,Uniforme,FolhaPonto,Cracha,Pendencias,UniformeCondicoes,BarbaFeita

st.sidebar.write("## Login")

with open("Supervisores.txt", "r", encoding="utf-8") as arquivo:
    credenciais = [linha.strip().split(";") for linha in arquivo if linha.strip()]

supervisores = sorted([item[0] for item in credenciais], key=str.casefold)
supervisor = st.sidebar.selectbox(
    "Supervisor *",
    ["Selecione o supervisor"] + supervisores,
    key="supervisor"
)

senha = st.sidebar.text_input(
    "Senha *",
    type="password", #mascarar a senha digitada
    max_chars=4,
    key="senha_login"
)

col_supervisor=0
col_senha=1
if supervisor != "Selecione o supervisor" and len(senha) == 4:
    senhas = {item[col_supervisor]: item[col_senha] for item in credenciais if len(item) == 2}

    if senhas.get(supervisor) == senha:
        st.sidebar.success("Login autorizado!")
        login_ok = True
    else:
        st.sidebar.error("Senha incorreta!")
        login_ok = False
else:
    login_ok = False

import numpy as np
import streamlit as st


_TAXA = 44100  # amostras por segundo


def _wav_base64(notas):
    """Gera um WAV em memória a partir de [(frequência, duração), ...]."""
    quadros = bytearray()
    for frequencia, duracao, volume in notas:
        n = int(_TAXA * duracao)
        fade = max(1, int(_TAXA * 0.01))  # 10 ms, evita o "clique"
        for i in range(n):
            envelope = min(1.0, i / fade, (n - i) / fade)
            amostra = volume * envelope * math.sin(
                2 * math.pi * frequencia * i / _TAXA
            )
            quadros += struct.pack("<h", int(32767 * amostra))

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)  # mono
        wav.setsampwidth(2)  # 16 bits
        wav.setframerate(_TAXA)
        wav.writeframes(bytes(quadros))
    return base64.b64encode(buffer.getvalue()).decode("ascii")

def _tocar(notas, chave=None):
    if chave is not None:
        tocados = st.session_state.setdefault("_bips_tocados", set())
        if chave in tocados:
            return
        tocados.add(chave)
    audio = _wav_base64(notas)
    st.markdown(
        f'<audio autoplay src="data:audio/wav;base64,{audio}"></audio>',
        unsafe_allow_html=True,
    )
def tocar_bip(frequencia=880, duracao=0.3, volume=0.5, chave=None):
    """Um bip simples, sem mostrar player na tela."""
    _tocar([(frequencia, duracao, volume)], chave=chave)
def tocar_sucesso(chave=None):
    """Dois tons subindo: confirmação."""
    _tocar([(660, 0.15, 0.5), (990, 0.25, 0.5)], chave=chave)
def tocar_erro(chave=None):
    """Dois tons descendo: algo deu errado."""
    _tocar([(440, 0.2, 0.5), (330, 0.3, 0.5)], chave=chave)
#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
def capturar_geolocalizacao(chave="geoloc"):
    """Captura a localização automaticamente e devolve "lat,lon" ou ""."""
    resultado = get_geolocation(component_key=f"{chave}_componente")

    if resultado and "coords" in resultado:
        latitude = resultado["coords"]["latitude"]
        longitude = resultado["coords"]["longitude"]
        if latitude is not None and longitude is not None:
            st.session_state[chave] = f"{latitude:.6f},{longitude:.6f}"
    elif resultado and "error" in resultado:
        # Permissão negada ou localização indisponível:
        # guarda o erro para o programa poder avisar o usuário.
        st.session_state[f"{chave}_erro"] = resultado["error"].get("message", "")

    return st.session_state.get(chave, "")


def limpar_geolocalizacao(chave="geoloc"):
    """Apaga a localização guardada, para capturar de novo na próxima visita."""
    st.session_state.pop(chave, None)
    st.session_state.pop(f"{chave}_erro", None)


#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@

#executar o código de cadastro de visitas apenas se o login for autorizado 
if login_ok:
    tocar_sucesso(chave="sucesso")
    st.sidebar.write("## Cadastrar visita")
    from datetime import datetime
    from zoneinfo import ZoneInfo
    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    Data=agora.date()
    Hora=agora.time().replace(second=0, microsecond=0)
    
    # Capturar geolocalização inicial
    geoloc_ini = capturar_geolocalizacao("geoloc_ini")


    #selecionar o condomínio, de dentro de uma lista ordenada alfabeticamente, com a primeira opção sendo "Selecione o condomínio"
    with open("Condominios.txt", "r", encoding="utf-8") as arquivo:
        condominios = [linha.strip() for linha in arquivo if linha.strip()]
        condominios = sorted(condominios, key=str.casefold)
        condo = st.sidebar.selectbox("Condomínio *", ["Selecione o condomínio"] + condominios, key="condo")
    #selecionar o colaborador, de dentro de uma lista ordenada alfabeticamente, com a primeira opção sendo "Selecione o funcionário"
    with open("Colaboradores.txt", "r", encoding="utf-8") as arquivo:
        dados_colaboradores = [
        linha.strip().split(";")
        for linha in arquivo if linha.strip()
    ]
    funcoes = {
        item[0].strip(): item[1].strip()
        for item in dados_colaboradores
    }
 
 # Carregar colaboradores uma única vez: dicionário nome -> função
    with open("Colaboradores.txt", "r", encoding="utf-8") as arquivo:
        dados_colaboradores = [
            linha.strip().split(";")
            for linha in arquivo if linha.strip()
        ]
    funcao_do_colaborador = {
        item[0].strip(): item[1].strip()
        for item in dados_colaboradores
        if len(item) >= 2
    }
    colaboradores = sorted(funcao_do_colaborador.keys(), key=str.casefold)

# Carregar a lista de funções uma única vez
    with open("Funcoes.txt", "r", encoding="utf-8") as arquivo:
        lista_funcoes = sorted(
            [linha.strip().split(";")[-1].strip()
            for linha in arquivo if linha.strip()],
            key=str.casefold
        )
    colaborador1 = st.sidebar.selectbox(
        "Colaborador 1 *",
        ["Selecione o colaborador"] + colaboradores,
        key="colaborador1"
    )
    funcao1 = st.sidebar.selectbox(
        "Função *",
        ["Selecione a função do colaborador 1"] + lista_funcoes,
        key="funcao1"
    )
    obscolab1 = st.sidebar.text_area("Obs. colab 1", key="obscolab1")
    colaborador2 = st.sidebar.selectbox(
        "Colaborador 2 *",
        ["Selecione o colaborador"] + colaboradores,
        key="colaborador2"
    )
    funcao2 = st.sidebar.selectbox(
        "Função *",
        ["Selecione a função do colaborador 2"] + lista_funcoes,
        key="funcao2"
    )
    obscolab2 = st.sidebar.text_area("Obs. colab 2", key="obscolab2")
    obs = st.sidebar.text_area("Observações", key="obs")
    limpeza = st.sidebar.radio("Limpeza realizada?", ["Não", "Sim"], horizontal=True, key="limpeza")
    limpezaproduto = st.sidebar.radio("Produtos de limpeza verificados?", ["Não", "Sim"], horizontal=True, key="limpezaproduto")
    limpezacronograma = st.sidebar.radio("Cronograma de limpeza verificado?", ["Não", "Sim"], horizontal=True, key="limpezacronograma")
    limpezacondominio = st.sidebar.radio("Ronda de limpeza do condomínio realizada?", ["Não", "Sim"], horizontal=True, key="limpezacondominio")
    limpezaportaria = st.sidebar.radio("Limpeza da portaria realizada?", ["Não", "Sim"], horizontal=True        , key="limpezaportaria")
    uniforme = st.sidebar.radio("Uniforme do funcionário em ordem?", ["Não", "Sim"], horizontal=True, key="uniforme")
    folhaponto = st.sidebar.radio("Folha de ponto assinada?", ["Não", "Sim"], horizontal=True, key="folhaponto")
    cracha = st.sidebar.radio("Crachá do funcionário em ordem?", ["Não", "Sim"], horizontal=True, key="cracha")
    pendencias = st.sidebar.radio("Pendências para próxima visita?", ["Não", "Sim"], horizontal=True, key="pendencias")
    uniformecondicoes = st.sidebar.radio("Uniforme do funcionário em boas condições?", ["Não", "Sim"], horizontal=True, key="uniformecondicoes")
    barbafeita = st.sidebar.radio("Barba do funcionário feita?", ["Não", "Sim"], horizontal=True, key="barbafeita")

    # Passo 3: Salvar a visita na base de dados, criando uma função, que será chamada quando o botão for clicado

    def cadastrar_visita():

    # 1. Verificar os campos obrigatórios
        campos_faltando = []

        if st.session_state.condo == "Selecione o condomínio":
            campos_faltando.append("condo")

        if st.session_state.colaborador1 == "Selecione o colaborador":
            campos_faltando.append("colaborador1")

        if st.session_state.colaborador2 == "Selecione o colaborador":
            campos_faltando.append("colaborador2")

        # 2. Se faltar algum campo, não cadastrar
            if campos_faltando:
                st.session_state.erro_cadastro = (
                    "Preencha os campos obrigatórios: "
                    + ", ".join(campos_faltando)
                    + "."
                )
                return

    # 3. Se tudo estiver preenchido, limpar a mensagem de erro
        st.session_state.erro_cadastro = ""

    # 4. Carregar a tabela atual
        tabela = pd.read_excel("visitas.xlsx")

    # 5. Preparar os dados da nova visita
        #calcular a duração da visita em minutos, considerando a hora de início e a hora de fim, e armazenar na coluna "duração"        
        from datetime import datetime
        from zoneinfo import ZoneInfo
        agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
        Data=agora.date()
        hora_fim=agora.time().replace(second=0, microsecond=0)
        duracao = (hora_fim.hour * 60 + hora_fim.minute - Hora.hour * 60 - Hora.minute)
        #caso a visita for efetuado por volta da meia noite, a duração será negativa, então somar 24 horas em minutos para corrigir
        if duracao < 0:
            duracao += 24 * 60       
        #gravar tudo em vistas.xl
        nova_visita = [
            Data,
            Hora,
            supervisor,
            condo,
            colaborador1,
            funcao1,
            obscolab1,    
            colaborador2,
            funcao2,
            obscolab2,
            obs,
            limpeza,
            limpezaproduto,
            limpezacronograma,
            limpezacondominio,
            limpezaportaria,
            uniforme,
            folhaponto,
            cracha,
            pendencias,
            uniformecondicoes,
            barbafeita,
            geoloc_ini,
            hora_fim,
            "geoloc_fim",
            duracao
            ]

    # 6. Adicionar a visita e gravar o Excel
 #       tabela.loc[len(tabela)] = nova_visita
 #       tabela.to_excel("visitas.xlsx", index=False)
        salvar_visita(nova_visita)

    # 7. Confirmar o cadastro
        st.toast("Visita cadastrada!", icon="😇")

    # 8. Limpar os campos para a próxima visita
        st.session_state.condo = "Selecione o condomínio"
        st.session_state.colaborador1 = "Selecione o colaborador"
        st.session_state.funcao1 = "Selecione a função"
        st.session_state.colaborador2 = "Selecione o colaborador"
        st.session_state.funcao2 = "Selecione a função"
        st.session_state.obs = ""
        st.session_state.limpeza = False
        st.session_state.limpezaproduto = False
        st.session_state.limpezacronograma = False
        st.session_state.limpezacondominio = False
        st.session_state.limpezaportaria = False
        st.session_state.uniforme = False
        st.session_state.folhaponto = False
        st.session_state.cracha = False
        st.session_state.pendencias = False
        st.session_state.uniformecondicoes = False
        st.session_state.barbafeita = False

    botao = st.sidebar.button(
        "Cadastrar visita",
        on_click=cadastrar_visita
    )

    if st.session_state.get("erro_cadastro"):
        st.sidebar.error(st.session_state.erro_cadastro)
    # Passo 4: Mostrar a base de dados na telafiltrada apenas com as visitas do supervisor logado, sem a coluna de supervisor
    st.write("### Visitas cadastradas por", supervisor, "(supervisor logado).")

    #mostra a tabela 
    tabela["Data"] = pd.to_datetime(tabela["Data"]).dt.strftime("%d/%m/%Y")
    tabela_filtrada = tabela[tabela["Supervisor"] == supervisor]
    st.dataframe(tabela_filtrada.drop(columns=["Supervisor"]))

    # Passo 5: Criar o dashboard publicando os gráficos de pizza
    st.write("## Dashboard")

    grafico2 = px.pie(tabela, 
                    names="Supervisor",
                    title="Distribuição de visitas por supervisor"
                    )
    st.plotly_chart(grafico2)
    grafico3 = px.pie(tabela, 
                    names="Condominio", 
                    title="Distribuição de visitas por condomínio"
                    )
    st.plotly_chart(grafico3)
    grafico4 = px.pie(tabela, 
                    names="Limpeza", 
                    title="Distribuição de limpezas"
                    )
    st.plotly_chart(grafico4)
    grafico5 = px.pie(tabela, 
                    names="FolhaPonto", 
                    title="Distribuição de folhas de ponto assinadas"
                    )
    st.plotly_chart(grafico5)
    grafico6 = px.pie(tabela, 
                    names="Cracha", 
                    title="Distribuição de crachás em ordem"
                    )
    st.plotly_chart(grafico6)
