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

        colunas_pedidos = {
            linha["name"]
            for linha in conexao.execute("PRAGMA table_info(pedidos)").fetchall()
        }
        if "data_criacao" not in colunas_pedidos:
            conexao.execute("ALTER TABLE pedidos ADD COLUMN data_criacao TEXT")
        if "hora_entrega" not in colunas_pedidos:
            conexao.execute("ALTER TABLE pedidos ADD COLUMN hora_entrega TEXT")

        conexao.commit()

    criar_root()

def criar_root():
    usuario = consultar(
        "SELECT id FROM usuarios WHERE email_corporativo = ?",
        (email_root,)
    )
    if not usuario:
        executar(
            """
            INSERT INTO usuarios
            (nome_completo, cpf, setor, email_corporativo, senha, situacao)
            VALUES (?, ?, ?, ?, ?, 'Ativo')
            """,
            (
                "Root",
                "000.000.000-00",
                "Administração",
                email_root,
                criptografar_senha(senha_root)
            )
        )

def buscar_usuario_login(email, senha):
    resultado = consultar(
        """
        SELECT id, nome_completo, cpf, setor,
               email_corporativo, situacao
        FROM usuarios
        WHERE email_corporativo = ? COLLATE NOCASE
          AND senha = ?
          AND situacao = 'Ativo'
        """,
        (email.strip(), criptografar_senha(senha))
    )
    return resultado[0] if resultado else None

def listar_usuarios():
    return consultar(
        """
        SELECT id, nome_completo, cpf, setor,
               email_corporativo, situacao
        FROM usuarios
        ORDER BY id
        """
    )

def cadastrar_usuario(nome, cpf, setor, email, senha):
    nome, cpf, setor, email = (
        nome.strip(), cpf.strip(), setor.strip(), email.strip()
    )
    if not all((nome, cpf, setor, email, senha)):
        return False, "Preencha todos os campos."
    erro = validar_senha(senha)
    if erro:
        return False, erro

    try:
        executar(
            """
            INSERT INTO usuarios
            (nome_completo, cpf, setor, email_corporativo, senha, situacao)
            VALUES (?, ?, ?, ?, ?, 'Ativo')
            """,
            (nome, cpf, setor, email, criptografar_senha(senha))
        )
        return True, "Funcionário cadastrado com sucesso!"
    except sqlite3.IntegrityError:
        return False, "CPF ou e-mail já cadastrado."

def atualizar_usuario(id_usuario, nome, setor, situacao, nova_senha="",
                      cpf=None, email=None):
    if not nome.strip():
        return False, "O nome não pode ficar vazio."
    if nova_senha:
        erro = validar_senha(nova_senha)
        if erro:
            return False, erro

    campos = ["nome_completo = ?", "setor = ?", "situacao = ?"]
    valores = [nome.strip(), setor, situacao]

    if cpf is not None:
        campos.append("cpf = ?")
        valores.append(cpf.strip())
    if email is not None:
        campos.append("email_corporativo = ?")
        valores.append(email.strip())
    if nova_senha:
        campos.append("senha = ?")
        valores.append(criptografar_senha(nova_senha))

    valores.append(id_usuario)
    try:
        executar(
            f"UPDATE usuarios SET {', '.join(campos)} WHERE id = ?",
            tuple(valores)
        )
        return True, "Funcionário atualizado com sucesso!"
    except sqlite3.IntegrityError:
        return False, "CPF ou e-mail já cadastrado por outro funcionário."

def inativar_usuario(id_usuario):
    return atualizar_situacao_usuario(id_usuario, "Inativo")

def ativar_usuario(id_usuario):
    return atualizar_situacao_usuario(id_usuario, "Ativo")

def atualizar_situacao_usuario(id_usuario, situacao):
    if situacao not in ("Ativo", "Inativo"):
        return False, "Situação inválida."
    executar("UPDATE usuarios SET situacao = ? WHERE id = ?",
             (situacao, id_usuario))
    return True, "Situação atualizada com sucesso!"

def autenticar_adm_exclusao(email_ou_nome, senha):
    resultado = consultar(
        """
        SELECT id FROM usuarios
        WHERE setor = 'Administração'
          AND situacao = 'Ativo'
          AND (email_corporativo = ? COLLATE NOCASE
               OR nome_completo = ? COLLATE NOCASE)
          AND senha = ?
        """,
        (
            email_ou_nome.strip(),
            email_ou_nome.strip(),
            criptografar_senha(senha)
        )
    )
    return bool(resultado)

def listar_pedidos():
    return consultar("SELECT * FROM pedidos ORDER BY id DESC")

def listar_pedidos_montagem():
    return listar_pedidos()

def excluir_pedido(id_pedido):
    executar("DELETE FROM pedidos WHERE id = ?", (id_pedido,))
    return True, "Pedido excluído com sucesso!"

def atualizar_status_pedido(id_pedido, novo_status):
    status_permitidos = ["Pendente", "Em progresso", "Finalizado"]
    if novo_status not in status_permitidos:
        return False, "Status inválido."
    existe = consultar("SELECT id FROM pedidos WHERE id = ?", (id_pedido,))
    if not existe:
        return False, "Pedido não encontrado."
    executar("UPDATE pedidos SET status = ? WHERE id = ?",
             (novo_status, id_pedido))
    return True, "Status do pedido atualizado com sucesso!"

def listar_estoque():
    produtos = consultar(
        """
        SELECT id, nome, tipo, quantidade, estoque_minimo
        FROM produtos
        WHERE situacao = 'Ativo'
        ORDER BY nome
        """
    )
    resultado = []
    for produto in produtos:
        quantidade = produto["quantidade"]
        minimo = produto["estoque_minimo"]
        situacao = (
            "Zerado" if quantidade <= 0
            else "Baixo" if quantidade <= minimo
            else "Normal"
        )
        resultado.append({
            "id": produto["id"],
            "produto": produto["nome"],
            "tipo": produto["tipo"],
            "quantidade": quantidade,
            "situacao": situacao
        })
    return resultado

def listar_produtos_estoque():
    return consultar(
        """
        SELECT id, nome, variacao, quantidade
        FROM produtos
        WHERE situacao = 'Ativo'
        ORDER BY nome
        """
    )

def registrar_entrada_estoque(id_produto, quantidade, motivo="Reposição"):
    if quantidade <= 0:
        return False, "Informe uma quantidade maior que zero."
    with closing(conectar()) as conexao:
        cursor = conexao.cursor()
        produto = cursor.execute(
            "SELECT id FROM produtos WHERE id = ? AND situacao = 'Ativo'",
            (id_produto,)
        ).fetchone()
        if produto is None:
            return False, "Produto não encontrado ou inativo."
        cursor.execute(
            "UPDATE produtos SET quantidade = quantidade + ? WHERE id = ?",
            (quantidade, id_produto)
        )
        cursor.execute(
            """
            INSERT INTO movimentacoes_estoque
            (produto_id, tipo, quantidade, motivo, data)
            VALUES (?, 'Entrada', ?, ?, ?)
            """,
            (id_produto, quantidade, motivo,
             datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
        )
        conexao.commit()
    return True, "Entrada registrada com sucesso."

def registrar_saida_estoque(id_produto, quantidade, motivo):
    if quantidade <= 0:
        return False, "Informe uma quantidade maior que zero."
    if not motivo:
        return False, "Selecione o motivo da saída."
    with closing(conectar()) as conexao:
        cursor = conexao.cursor()
        produto = cursor.execute(
            """
            SELECT quantidade FROM produtos
            WHERE id = ? AND situacao = 'Ativo'
            """,
            (id_produto,)
        ).fetchone()
        if produto is None:
            return False, "Produto não encontrado ou inativo."
        if quantidade > produto["quantidade"]:
            return False, "A quantidade de saída é maior que o estoque disponível."
        cursor.execute(
            "UPDATE produtos SET quantidade = quantidade - ? WHERE id = ?",
            (quantidade, id_produto)
        )
        cursor.execute(
            """
            INSERT INTO movimentacoes_estoque
            (produto_id, tipo, quantidade, motivo, data)
            VALUES (?, 'Saída', ?, ?, ?)
            """,
            (id_produto, quantidade, motivo,
             datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
        )
        conexao.commit()
    return True, "Saída registrada com sucesso."

