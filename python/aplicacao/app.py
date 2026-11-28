import streamlit as st
import pandas as pd
from datetime import datetime, date
import banco

st.set_page_config(
    page_title="Com carinho, Flor - Sistema",
    layout="wide"
)

banco.criar_tabelas()

setores = {
    "Administração": ["Cadastrar funcionário", "Gerenciar usuários"],
    "Financeiro": ["Movimentações", "Pagamentos"],
    "Atendimento ao Cliente": ["Cadastrar novo pedido", "Consultar Pedidos"],
    "Gestão de E-commerce": ["Catálogo de produtos"],
    "Estoque": ["Estoque"],
    "Montagem": ["Fila de montagem"],
}

def consultar(sql, parametros=()):
    return banco.consultar(sql, parametros)

def executar(sql, parametros=()):
    banco.executar(sql, parametros)

def dinheiro(valor):
    return f"R$ {float(valor or 0):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def converter_valor(texto):
    try:
        texto = str(texto).strip().replace("R$", "").replace(" ", "")
        if "," in texto:
            texto = texto.replace(".", "").replace(",", ".")
        valor = float(texto)
        if valor < 0:
            return None
        return valor
    except (ValueError, TypeError):
        return None

def formatar_data(valor):
    if not valor:
        return ""
    return str(valor)

def buscar_usuario(id_usuario):
    resultado = consultar("SELECT * FROM usuarios WHERE id = ?", (id_usuario,))
    return resultado[0] if resultado else None