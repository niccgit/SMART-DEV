import sqlite3
import hashlib
from contextlib import closing
from datetime import datetime

DB_NAME = "floricultura.db"
email_root = "root@email.com"
senha_root = "1234"

def conectar():
    conexao = sqlite3.connect(DB_NAME)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao

def consultar(sql, parametros=()):
    with closing(conectar()) as conexao:
        cursor = conexao.execute(sql, parametros)
        return [dict(linha) for linha in cursor.fetchall()]

def executar(sql, parametros=()):
    with closing(conectar()) as conexao:
        cursor = conexao.execute(sql, parametros)
        conexao.commit()
        return cursor.lastrowid

def criptografar_senha(senha):
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()

def validar_senha(senha):
    if len(senha) < 8 or len(senha) > 14:
        return "A senha deve ter de 8 a 14 caracteres."
    if not any(letra.isupper() for letra in senha):
        return "A senha precisa de no mínimo uma letra maiúscula."
    if not any(letra.islower() for letra in senha):
        return "A senha precisa de no mínimo uma letra minúscula."
    if not any(numero.isdigit() for numero in senha):
        return "A senha precisa de no mínimo um número."
    return None

def criar_tabelas():
    comandos = [
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_completo TEXT NOT NULL,
            cpf TEXT UNIQUE NOT NULL,
            setor TEXT NOT NULL,
            email_corporativo TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            situacao TEXT NOT NULL DEFAULT 'Ativo'
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS movimentacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            descricao TEXT NOT NULL,
            tipo TEXT NOT NULL,
            valor REAL NOT NULL CHECK(valor >= 0)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS pagamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            funcionario TEXT NOT NULL,
            setor TEXT NOT NULL,
            mes_referencia TEXT NOT NULL,
            valor REAL NOT NULL CHECK(valor >= 0),
            status TEXT NOT NULL DEFAULT 'Pendente'
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_cliente TEXT NOT NULL,
            anonimo INTEGER NOT NULL DEFAULT 0,
            variacao_buque TEXT NOT NULL,
            qtd_itens INTEGER NOT NULL DEFAULT 1,
            variacao_acessorio TEXT NOT NULL,
            valor_total REAL NOT NULL DEFAULT 0,
            mensagem_cartao TEXT NOT NULL DEFAULT '',
            frete_total REAL NOT NULL DEFAULT 0,
            endereco_entrega TEXT NOT NULL,
            entrega_agendada INTEGER NOT NULL DEFAULT 0,
            data_hora_entrega TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pendente',
            data_criacao TEXT,
            hora_entrega TEXT
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            nome TEXT NOT NULL,
            variacao TEXT NOT NULL,
            preco REAL NOT NULL CHECK(preco >= 0),
            descricao TEXT NOT NULL DEFAULT '',
            imagem TEXT NOT NULL DEFAULT '',
            quantidade INTEGER NOT NULL DEFAULT 0,
            estoque_minimo INTEGER NOT NULL DEFAULT 5,
            situacao TEXT NOT NULL DEFAULT 'Ativo'
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS movimentacoes_estoque (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            motivo TEXT,
            data TEXT NOT NULL,
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        )
        """
    ]

    with closing(conectar()) as conexao:
        for comando in comandos:
            conexao.execute(comando)
