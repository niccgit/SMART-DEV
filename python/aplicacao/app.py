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

@st.dialog("Excluir pedido")
def excluir_pedido(pedido):
    st.markdown(
        """
        <style>
        div[data-testid="stDialog"] div[role="dialog"] {
            background-color: #fdf6ef;
            border-radius: 20px;
            padding: 8px 12px 16px 12px;
        }
        div[data-testid="stDialog"] h2 {
            color: #c94a38 !important;
            font-weight: 700 !important;
            font-size: 1.35rem !important;
        }
        div[data-testid="stDialog"] label p {
            font-size: 0.78rem !important;
            font-weight: 700 !important;
            letter-spacing: 0.04em;
            color: #c94a38 !important;
            text-transform: uppercase;
        }
        div[data-testid="stDialog"] input {
            background-color: #ffffff !important;
            border: 1.5px solid #f4a261 !important;
            border-radius: 999px !important;
            padding: 0.45rem 0.95rem !important;
            color: #4a3525 !important;
        }
        div[data-testid="stDialog"] input::placeholder {
            color: #b8a89a !important;
        }
        div[data-testid="stDialog"] button[kind="primary"] {
            background-color: #c94a38 !important;
            border: none !important;
            color: #ffffff !important;
            border-radius: 999px !important;
            font-weight: 600 !important;
            padding: 0.45rem 1.1rem !important;
        }
        div[data-testid="stDialog"] button[kind="primary"]:hover {
            background-color: #b03d2d !important;
        }
        div[data-testid="stDialog"] button[kind="secondary"] {
            background-color: #f7dec8 !important;
            border: none !important;
            color: #8c5238 !important;
            border-radius: 999px !important;
            font-weight: 600 !important;
            padding: 0.45rem 1.1rem !important;
        }
        div[data-testid="stDialog"] button[kind="secondary"]:hover {
            background-color: #efd0b4 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col_user, col_pass = st.columns(2)
    with col_user:
        usuario_adm = st.text_input(
            "USUÁRIO ADM*",
            placeholder="Digite o usuário de algum adm",
            key=f"adm_user_{pedido['id']}",
        )
    with col_pass:
        senha_adm = st.text_input(
            "SENHA ADM*",
            type="password",
            placeholder="Digite a senha de algum adm",
            key=f"adm_pass_{pedido['id']}",
        )

    erro = st.empty()

    col_esq, col_dir, _ = st.columns([1.2, 1.0, 1.2])
    with col_esq:
        confirmar = st.button(
            "Excluir pedido",
            type="primary",
            use_container_width=True,
            key=f"conf_exc_{pedido['id']}",
        )
    with col_dir:
        cancelar = st.button(
            "Cancelar",
            type="secondary",
            use_container_width=True,
            key=f"canc_exc_{pedido['id']}",
        )

    if cancelar:
        st.rerun()

    if confirmar:
        if not usuario_adm.strip() or not senha_adm:
            erro.error("Preencha o usuário e a senha do ADM.")
        elif not banco.autenticar_adm_exclusao(usuario_adm, senha_adm):
            erro.error("Usuário ou senha de ADM inválidos.")
        else:
            _, mensagem = banco.excluir_pedido(pedido["id"])
            st.session_state.msg_pedido_excluido = mensagem
            st.rerun()

if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = None

if "tela_atual" not in st.session_state:
    st.session_state.tela_atual = None

if st.session_state.usuario_logado is None:
    st.title("Com carinho, Flor")
    st.subheader("Sistema interno")
    st.write("Entre com seu e-mail corporativo e sua senha.")

    with st.form("form_login"):
        email = st.text_input("E-mail corporativo")
        senha = st.text_input("Senha", type="password")
        entrar = st.form_submit_button("Entrar")

    if entrar:
        usuario = banco.buscar_usuario_login(email, senha)
        if usuario:
            st.session_state.usuario_logado = usuario
            st.session_state.tela_atual = setores.get(
                usuario["setor"], ["Cadastrar funcionário"]
            )[0]
            st.rerun()
        else:
            st.error("E-mail ou senha inválidos, ou usuário inativo.")

    with st.expander("Acesso inicial de administração"):
        st.write("E-mail: root@email.com")
        st.write("Senha: 1234")
        st.caption("Altere a senha da conta administrativa após o primeiro acesso.")
    st.stop()

with st.sidebar:
    st.title("Com carinho, Flor")
    st.write(f"**{usuario['nome_completo']}**")
    st.caption(setor_usuario)
    st.divider()

    visiveis = list(setores.keys()) if eh_admin else [setor_usuario]

    for setor in visiveis:
        paginas = setores.get(setor, [])
        with st.expander(setor, expanded=(st.session_state.tela_atual in paginas)):
            for pagina in paginas:
                if st.button(
                    pagina,
                    key=f"menu_{pagina}",
                    use_container_width=True,
                    type="primary" if st.session_state.tela_atual == pagina else "secondary"
                ):
                    st.session_state.tela_atual = pagina
                    st.rerun()

    st.divider()
    if st.button("Sair", use_container_width=True):
        st.session_state.usuario_logado = None
        st.session_state.tela_atual = None
        st.rerun()

tela = st.session_state.tela_atual
usuario = buscar_usuario(st.session_state.usuario_logado["id"])
if not usuario or usuario["situacao"] != "Ativo":
    st.session_state.usuario_logado = None
    st.session_state.tela_atual = None
    st.rerun()

st.session_state.usuario_logado = usuario
setor_usuario = usuario["setor"]
eh_admin = setor_usuario == "Administração"

with st.sidebar:
    st.title("Com carinho, Flor")
    st.write(f"**{usuario['nome_completo']}**")
    st.caption(setor_usuario)
    st.divider()

    visiveis = list(setores.keys()) if eh_admin else [setor_usuario]

    for setor in visiveis:
        paginas = setores.get(setor, [])
        with st.expander(setor, expanded=(st.session_state.tela_atual in paginas)):
            for pagina in paginas:
                if st.button(
                    pagina,
                    key=f"menu_{pagina}",
                    use_container_width=True,
                    type="primary" if st.session_state.tela_atual == pagina else "secondary"
                ):
                    st.session_state.tela_atual = pagina
                    st.rerun()

    st.divider()
    if st.button("Sair", use_container_width=True):
        st.session_state.usuario_logado = None
        st.session_state.tela_atual = None
        st.rerun()

tela = st.session_state.tela_atual

if tela == "Cadastrar funcionário":
    st.header("Cadastrar funcionário")

    with st.form("form_cadastro_funcionario", clear_on_submit=True):
        nome = st.text_input("Nome completo*")
        col1, col2 = st.columns(2)
        with col1:
            cpf = st.text_input("CPF*", max_chars=14)
        with col2:
            setor = st.selectbox("Setor*", ["Selecione"] + list(setores.keys()))
        col3, col4 = st.columns(2)
        with col3:
            email = st.text_input("E-mail corporativo*")
        with col4:
            senha = st.text_input("Senha*", type="password")

        st.caption("A senha deve ter de 8 a 14 caracteres, com letras maiúsculas, minúsculas e números.")
        salvar = st.form_submit_button("Cadastrar funcionário")

    if salvar:
        if setor == "Selecione":
            st.error("Selecione um setor.")
        else:
            sucesso, mensagem = banco.cadastrar_usuario(nome, cpf, setor, email, senha)
            if sucesso:
                st.success(mensagem)
            else:
                st.error(mensagem)

elif tela == "Gerenciar usuários":
    st.header("Gerenciar funcionários")

    usuarios = banco.listar_usuarios()
    if usuarios:
        tabela = pd.DataFrame([
            {
                "NOME": item["nome_completo"],
                "CPF": item["cpf"],
                "E-MAIL": item["email_corporativo"],
                "SETOR": item["setor"],
                "SITUAÇÃO": item["situacao"],
            }
            for item in usuarios
        ])
        st.dataframe(tabela, use_container_width=True, hide_index=True)

        opcoes = {
            f"{u['id']} - {u['nome_completo']} ({u['email_corporativo']})": u
            for u in usuarios
        }
        escolhido = st.selectbox("Selecione um funcionário", list(opcoes.keys()))
        funcionario = opcoes[escolhido]

        if funcionario["id"] == usuario["id"]:
            st.info("Você está selecionando sua própria conta administrativa.")

        acao = st.radio(
            "Ação",
            ["Editar dados", "Redefinir senha", "Inativar/Ativar"],
            horizontal=True
        )

       if acao == "Editar dados":
            with st.form("editar_funcionario"):
                novo_nome = st.text_input("Nome completo", funcionario["nome_completo"])
                novo_cpf = st.text_input("CPF", funcionario["cpf"])
                novo_email = st.text_input("E-mail", funcionario["email_corporativo"])
                nomes = list(setores.keys())
                indice = nomes.index(funcionario["setor"]) if funcionario["setor"] in nomes else 0
                novo_setor = st.selectbox("Setor", nomes, index=indice)
                salvar_edicao = st.form_submit_button("Salvar alterações")

            if salvar_edicao:
                try:
                    executar("""
                        UPDATE usuarios
                        SET nome_completo = ?, cpf = ?, email_corporativo = ?, setor = ?
                        WHERE id = ?
                    """, (novo_nome.strip(), novo_cpf.strip(), novo_email.strip(), novo_setor, funcionario["id"]))
                    st.success("Funcionário atualizado.")
                    st.rerun()
                except Exception as erro:
                    st.error(f"Não foi possível atualizar: {erro}")

        elif acao == "Redefinir senha":
            with st.form("redefinir_senha"):
                nova_senha = st.text_input("Nova senha", type="password")
                confirmar = st.text_input("Confirmar nova senha", type="password")
                salvar_senha = st.form_submit_button("Redefinir senha")

            if salvar_senha:
                if nova_senha != confirmar:
                    st.error("As senhas não coincidem.")
                else:
                    sucesso, mensagem = banco.atualizar_usuario(
                        funcionario["id"],
                        funcionario["nome_completo"],
                        funcionario["setor"],
                        funcionario["situacao"],
                        nova_senha
                    )
                    if sucesso:
                        st.success("Senha redefinida.")
                    else:
                        st.error(mensagem)

        else:
            st.write(f"Situação atual: **{funcionario['situacao']}**")
            if funcionario["situacao"] == "Ativo":
                if funcionario["id"] == usuario["id"]:
                    st.warning("Não é possível inativar a conta que está em uso.")
                elif st.button("Inativar funcionário"):
                    executar(
                        "UPDATE usuarios SET situacao = 'Inativo' WHERE id = ?",
                        (funcionario["id"],)
                    )
                    st.success("Funcionário inativado.")
                    st.rerun()
            else:
                if st.button("Ativar funcionário"):
                    executar(
                        "UPDATE usuarios SET situacao = 'Ativo' WHERE id = ?",
                        (funcionario["id"],)
                    )
                    st.success("Funcionário ativado.")
                    st.rerun()
    else:
        st.info("Nenhum funcionário cadastrado.")


elif tela == "Movimentações":
    st.header("Movimentações financeiras")

    filtro = st.selectbox("Filtrar por tipo", ["Todas", "Entrada", "Saida"])
    if filtro == "Todas":
        itens = consultar("SELECT * FROM movimentacoes ORDER BY id DESC")
    else:
        itens = consultar(
            "SELECT * FROM movimentacoes WHERE tipo = ? ORDER BY id DESC",
            (filtro,)
        )

    if itens:
        st.dataframe(pd.DataFrame([
            {
                "DATA": i["data"],
                "DESCRIÇÃO": i["descricao"],
                "TIPO": i["tipo"],
                "VALOR": dinheiro(i["valor"])
            } for i in itens
        ]), use_container_width=True, hide_index=True)
    else:
        st.info("Nenhuma movimentação encontrada.")

    st.subheader("Cadastrar movimentação")
    with st.form("nova_movimentacao", clear_on_submit=True):
        data_mov = st.date_input("Data", value=date.today())
        descricao = st.text_input("Descrição")
        tipo = st.selectbox("Tipo", ["Entrada", "Saida"])
        valor_txt = st.text_input("Valor (ex.: 150,00)")
        salvar_mov = st.form_submit_button("Salvar movimentação")

    if salvar_mov:
        valor = converter_valor(valor_txt)
        if not descricao.strip():
            st.error("Informe a descrição.")
        elif valor is None:
            st.error("Informe um valor válido e não negativo.")
        else:
            executar(
                "INSERT INTO movimentacoes (data, descricao, tipo, valor) VALUES (?, ?, ?, ?)",
                (data_mov.strftime("%d/%m/%Y"), descricao.strip(), tipo, valor)
            )
            st.success("Movimentação cadastrada.")
            st.rerun()

elif tela == "Pagamentos":
    st.header("Pagamentos")

    pagamentos = consultar("SELECT * FROM pagamentos ORDER BY id DESC")
    filtro_pag = st.selectbox("Filtrar situação", ["Todos", "Pendente", "Pago"])
    if filtro_pag != "Todos":
        pagamentos = [p for p in pagamentos if p["status"] == filtro_pag]

    if pagamentos:
        st.dataframe(pd.DataFrame([
            {
                "FUNCIONÁRIO": p["funcionario"],
                "SETOR": p["setor"],
                "REFERÊNCIA": p["mes_referencia"],
                "VALOR": dinheiro(p["valor"]),
                "STATUS": p["status"]
            } for p in pagamentos
        ]), use_container_width=True, hide_index=True)
    else:
        st.info("Nenhum pagamento encontrado.")

    st.subheader("Cadastrar pagamento")
    ativos = consultar("""
        SELECT nome_completo, setor FROM usuarios
        WHERE situacao = 'Ativo' ORDER BY nome_completo
    """)
    nomes = [f["nome_completo"] for f in ativos]

    with st.form("novo_pagamento", clear_on_submit=True):
        funcionario = st.selectbox("Funcionário", nomes if nomes else ["Nenhum funcionário ativo"])
        referencia = st.text_input("Mês de referência (MM/AAAA)")
        valor_txt = st.text_input("Valor")
        salvar = st.form_submit_button("Cadastrar pagamento")

    if salvar:
        valor = converter_valor(valor_txt)
        if not nomes:
            st.error("Cadastre um funcionário ativo primeiro.")
        elif not referencia.strip():
            st.error("Informe o mês de referência.")
        elif valor is None:
            st.error("Informe um valor válido.")
        else:
            setor_func = next(f["setor"] for f in ativos if f["nome_completo"] == funcionario)
            executar("""
                INSERT INTO pagamentos (funcionario, setor, mes_referencia, valor, status)
                VALUES (?, ?, ?, ?, 'Pendente')
            """, (funcionario, setor_func, referencia.strip(), valor))
            st.success("Pagamento cadastrado.")
            st.rerun()

    todos = consultar("SELECT * FROM pagamentos ORDER BY id DESC")
    if todos:
        st.subheader("Atualizar pagamento")
        mapa = {
            f"#{p['id']} - {p['funcionario']} - {p['mes_referencia']} - {p['status']}": p
            for p in todos
        }
        escolha = st.selectbox("Selecione o pagamento", list(mapa.keys()))
        pagamento = mapa[escolha]
        if pagamento["status"] != "Pago" and st.button("Marcar como pago"):
            executar("UPDATE pagamentos SET status = 'Pago' WHERE id = ?", (pagamento["id"],))
            st.success("Pagamento atualizado.")
            st.rerun()


elif tela == "Cadastrar novo pedido":
    st.header("Cadastrar novo pedido")

    produtos = consultar("""
        SELECT * FROM produtos
        WHERE situacao = 'Ativo'
        ORDER BY nome
    """)
    buques = [p for p in produtos if p["tipo"] == "Buquê"]
    acessorios = [p for p in produtos if p["tipo"] == "Acessório"]

    col1, col2 = st.columns(2)
    with col1:
        cliente = st.text_input("Nome do cliente")
        anonimo = st.checkbox("Pedido anônimo")
        mapa_buque = {f"{p['nome']} - {p['variacao']} ({dinheiro(p['preco'])})": p for p in buques}
        buque = st.selectbox("Buquê", ["Selecione"] + list(mapa_buque.keys()))
        mapa_acessorio = {f"{p['nome']} - {p['variacao']} ({dinheiro(p['preco'])})": p for p in acessorios}
        acessorio = st.selectbox("Acessório", ["Nenhum"] + list(mapa_acessorio.keys()))
        mensagem = st.text_area("Mensagem do cartão")
        endereco = st.text_area("Endereço de entrega")

    with col2:
        qtd = st.number_input("Quantidade de buquês", min_value=1, value=1, step=1)
        agendada = st.checkbox("Entrega agendada")
        if agendada:
            dia = st.date_input("Data da entrega", min_value=date.today())
            hora = st.time_input("Horário da entrega")
            entrega = datetime.combine(dia, hora).strftime("%d/%m/%Y %H:%M")
        else:
            entrega = "Imediata"
            st.write("Entrega: Imediata")
        frete_txt = st.text_input("Valor do frete", value="0,00")

        if buque != "Selecione":
            preco_buque = float(mapa_buque[buque]["preco"])
            preco_acessorio = 0.0
            if acessorio != "Nenhum":
                preco_acessorio = float(mapa_acessorio[acessorio]["preco"])
            subtotal = preco_buque * int(qtd) + preco_acessorio
            st.write(f"Subtotal dos produtos: **{dinheiro(subtotal)}**")
        else:
            st.write("Selecione um buquê para calcular o subtotal.")

    if st.button("Criar pedido"):
        if not anonimo and not cliente.strip():
            st.error("Informe o nome do cliente ou marque pedido anônimo.")
        elif buque == "Selecione":
            st.error("Selecione um buquê.")
        elif not endereco.strip():
            st.error("Informe o endereço de entrega.")
        else:
            frete = converter_valor(frete_txt)
            if frete is None:
                st.error("Informe um valor de frete válido.")
            else:
                prod_buque = mapa_buque[buque]
                prod_acessorio = mapa_acessorio.get(acessorio) if acessorio != "Nenhum" else None
                total = float(prod_buque["preco"]) * int(qtd)
                if prod_acessorio:
                    total += float(prod_acessorio["preco"])
                nome = "Admirador Secreto" if anonimo else cliente.strip()
                nome_acessorio = (
                    f"{prod_acessorio['nome']} - {prod_acessorio['variacao']}"
                    if prod_acessorio else "Nenhum"
                )
                executar("""
                    INSERT INTO pedidos
                    (nome_cliente, anonimo, variacao_buque, qtd_itens,
                     variacao_acessorio, valor_total, mensagem_cartao,
                     frete_total, endereco_entrega, entrega_agendada,
                     data_hora_entrega, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pendente')
                """, (
                    nome, int(anonimo),
                    f"{prod_buque['nome']} - {prod_buque['variacao']}",
                    int(qtd), nome_acessorio,
                    total, mensagem.strip(), frete,
                    endereco.strip(), int(agendada), entrega
                ))
                st.success("Pedido cadastrado com sucesso.")
                st.rerun()

elif tela == "Consultar Pedidos":
    st.header("Consultar pedidos")

    if "msg_pedido_excluido" in st.session_state:
        st.success(st.session_state.pop("msg_pedido_excluido"))

    filtro = st.selectbox(
        "Filtrar por status",
        ["Todos", "Pendente", "Em progresso", "Finalizado"]
    )
    pedidos = consultar("SELECT * FROM pedidos ORDER BY id DESC")
    if filtro != "Todos":
        pedidos = [p for p in pedidos if p["status"] == filtro]

    if not pedidos:
        st.info("Nenhum pedido encontrado.")
    else:
        mapa = {
            f"Pedido #{p['id']} - {p['nome_cliente']} - {p['status']}": p
            for p in pedidos
        }
        escolha = st.selectbox("Selecione um pedido", list(mapa.keys()))
        pedido = mapa[escolha]

        st.subheader(f"Pedido #{pedido['id']}")
        c1, c2 = st.columns(2)
        with c1:
            st.write(f"**Cliente:** {pedido['nome_cliente']}")
            st.write(f"**Buquê:** {pedido['variacao_buque']}")
            st.write(f"**Acessório:** {pedido['variacao_acessorio']}")
            st.write(f"**Quantidade:** {pedido['qtd_itens']}")
            st.write(f"**Mensagem:** {pedido['mensagem_cartao'] or 'Sem mensagem'}")
        with c2:
            st.write(f"**Endereço:** {pedido['endereco_entrega']}")
            st.write(f"**Entrega:** {pedido['data_hora_entrega']}")
            st.write(f"**Produtos:** {dinheiro(pedido['valor_total'])}")
            st.write(f"**Frete:** {dinheiro(pedido['frete_total'])}")
            st.write(f"**Status:** {pedido['status']}")

        with st.form("editar_pedido"):
            cliente = st.text_input("Nome do cliente", pedido["nome_cliente"])
            buque = st.text_input("Variação do buquê", pedido["variacao_buque"])
            qtd = st.number_input("Quantidade", min_value=1, value=int(pedido["qtd_itens"]))
            acessorio = st.text_input("Acessório", pedido["variacao_acessorio"])
            mensagem = st.text_area("Mensagem", pedido["mensagem_cartao"])
            endereco = st.text_area("Endereço", pedido["endereco_entrega"])
            valor_txt = st.text_input("Valor dos produtos", str(pedido["valor_total"]).replace(".", ","))
            frete_txt = st.text_input("Frete", str(pedido["frete_total"]).replace(".", ","))
            status_lista = ["Pendente", "Em progresso", "Finalizado"]
            indice = status_lista.index(pedido["status"]) if pedido["status"] in status_lista else 0
            status = st.selectbox("Status", status_lista, index=indice)
            salvar = st.form_submit_button("Salvar alterações")

        if salvar:
            valor = converter_valor(valor_txt)
            frete = converter_valor(frete_txt)
            if not cliente.strip() or not buque.strip() or not endereco.strip():
                st.error("Preencha os campos obrigatórios.")
            elif valor is None or frete is None:
                st.error("Informe valores válidos.")
            else:
                executar("""
                    UPDATE pedidos
                    SET nome_cliente = ?, variacao_buque = ?, qtd_itens = ?,
                        variacao_acessorio = ?, mensagem_cartao = ?,
                        endereco_entrega = ?, valor_total = ?, frete_total = ?,
                        status = ?
                    WHERE id = ?
                """, (
                    cliente.strip(), buque.strip(), int(qtd),
                    acessorio.strip(), mensagem.strip(),
                    endereco.strip(), valor, frete,
                    status, pedido["id"]
                ))
                st.success("Pedido atualizado.")
                st.rerun()

        if st.button("Excluir pedido", key=f"excluir_{pedido['id']}"):
            excluir_pedido(pedido)


elif tela == "Catálogo de produtos":
    st.header("Catálogo de produtos")

    produtos = consultar("SELECT * FROM produtos ORDER BY id DESC")
    filtro_tipo = st.selectbox("Tipo de produto", ["Todos", "Buquê", "Acessório"])
    filtro_sit = st.selectbox("Situação", ["Todas", "Ativo", "Inativo"])

    visiveis = produtos
    if filtro_tipo != "Todos":
        visiveis = [p for p in visiveis if p["tipo"] == filtro_tipo]
    if filtro_sit != "Todas":
        visiveis = [p for p in visiveis if p["situacao"] == filtro_sit]

    if visiveis:
        st.dataframe(pd.DataFrame([
            {
                "NOME": p["nome"],
                "TIPO": p["tipo"],
                "VARIAÇÃO": p["variacao"],
                "PREÇO": dinheiro(p["preco"]),
                "ESTOQUE": p["quantidade"],
                "SITUAÇÃO": p["situacao"]
            } for p in visiveis
        ]), use_container_width=True, hide_index=True)
    else:
        st.info("Nenhum produto encontrado.")

  st.subheader("Cadastrar produto")
    with st.form("novo_produto", clear_on_submit=True):
        tipo = st.selectbox("Tipo", ["Buquê", "Acessório"])
        nome = st.text_input("Nome do produto")
        variacao = st.text_input("Variação")
        preco_txt = st.text_input("Preço")
        descricao = st.text_area("Descrição")
        salvar = st.form_submit_button("Cadastrar produto")

    if salvar:
        preco = converter_valor(preco_txt)
        if not nome.strip() or not variacao.strip() or not descricao.strip():
            st.error("Preencha nome, variação e descrição.")
        elif preco is None or preco <= 0:
            st.error("Informe um preço válido maior que zero.")
        else:
            executar("""
                INSERT INTO produtos
                (tipo, nome, variacao, preco, descricao, quantidade, estoque_minimo, situacao)
                VALUES (?, ?, ?, ?, ?, 0, 5, 'Ativo')
            """, (tipo, nome.strip(), variacao.strip(), preco, descricao.strip()))
            st.success("Produto cadastrado.")
            st.rerun()

  if produtos:
        st.subheader("Editar ou alterar situação")
        mapa = {
            f"#{p['id']} - {p['nome']} ({p['variacao']})": p
            for p in produtos
        }
        escolha = st.selectbox("Selecione o produto", list(mapa.keys()))
        produto = mapa[escolha]

        with st.form("editar_produto"):
            ed_nome = st.text_input("Nome", produto["nome"])
            ed_tipo = st.selectbox("Tipo", ["Buquê", "Acessório"], index=0 if produto["tipo"] == "Buquê" else 1)
            ed_variacao = st.text_input("Variação", produto["variacao"])
            ed_preco_txt = st.text_input("Preço", str(produto["preco"]).replace(".", ","))
            ed_descricao = st.text_area("Descrição", produto["descricao"])
            salvar_ed = st.form_submit_button("Salvar produto")

        if salvar_ed:
            ed_preco = converter_valor(ed_preco_txt)
            if not ed_nome.strip() or not ed_variacao.strip() or not ed_descricao.strip() or ed_preco is None or ed_preco <= 0:
                st.error("Verifique os campos e o preço.")
            else:
                executar("""
                    UPDATE produtos
                    SET nome = ?, tipo = ?, variacao = ?, preco = ?, descricao = ?
                    WHERE id = ?
                """, (ed_nome.strip(), ed_tipo, ed_variacao.strip(), ed_preco, ed_descricao.strip(), produto["id"]))
                st.success("Produto atualizado.")
                st.rerun()

        if produto["situacao"] == "Ativo":
            if st.button("Inativar produto"):
                executar("UPDATE produtos SET situacao = 'Inativo' WHERE id = ?", (produto["id"],))
                st.success("Produto inativado.")
                st.rerun()
        else:
            if st.button("Ativar produto"):
                executar("UPDATE produtos SET situacao = 'Ativo' WHERE id = ?", (produto["id"],))
                st.success("Produto ativado.")
                st.rerun()


elif tela == "Estoque":
    st.header("Visão do estoque")

    estoque = banco.listar_estoque()
    if estoque:
        st.dataframe(pd.DataFrame([
            {
                "PRODUTO": p["produto"],
                "TIPO": p["tipo"],
                "QUANTIDADE": p["quantidade"],
                "SITUAÇÃO": p["situacao"]
            } for p in estoque
        ]), use_container_width=True, hide_index=True)
        baixos = [p for p in estoque if p["situacao"] in ("Baixo", "Zerado")]
        if baixos:
            st.warning(f"{len(baixos)} produto(s) com estoque baixo ou zerado.")
    else:
        st.info("Não há produtos ativos cadastrados.")

   st.subheader("Registrar movimentação")
    modo = st.radio("Tipo de movimentação", ["Entrada", "Saída"], horizontal=True)
    lista = banco.listar_produtos_estoque()

    if lista:
        mapa = {f"{p['nome']} (código {p['id']})": p["id"] for p in lista}
        with st.form("form_movimentacao_estoque"):
            escolhido = st.selectbox("Produto", list(mapa.keys()))
            qtd = st.number_input("Quantidade", min_value=1, step=1, value=1)
            motivo = ""
            if modo == "Saída":
                motivo = st.selectbox(
                    "Motivo da saída",
                    ["Venda", "Montagem", "Perda/avaria", "Ajuste de estoque", "Outro"]
                )
            salvar = st.form_submit_button("Registrar")

        if salvar:
            id_produto = mapa[escolhido]
            if modo == "Entrada":
                sucesso, mensagem = banco.registrar_entrada_estoque(id_produto, int(qtd))
            else:
                sucesso, mensagem = banco.registrar_saida_estoque(id_produto, int(qtd), motivo)
            if sucesso:
                st.success(mensagem)
                st.rerun()
            else:
                st.error(mensagem)
    else:
        st.info("Cadastre um produto ativo no catálogo antes de movimentar o estoque.")

    historico = consultar("""
        SELECT me.id, p.nome AS produto, me.tipo, me.quantidade,
               me.motivo, me.data
        FROM movimentacoes_estoque me
        JOIN produtos p ON p.id = me.produto_id
        ORDER BY me.id DESC
    """)
    st.subheader("Histórico de movimentações")
    if historico:
        st.dataframe(pd.DataFrame([
            {
                "PRODUTO": h["produto"],
                "TIPO": h["tipo"],
                "QUANTIDADE": h["quantidade"],
                "MOTIVO": h["motivo"],
                "DATA": h["data"]
            } for h in historico
        ]), use_container_width=True, hide_index=True)
    else:
        st.info("Nenhuma movimentação de estoque registrada.")


elif tela == "Fila de montagem":
    st.header("Fila de montagem")

    pedidos = banco.listar_pedidos_montagem()
    if not pedidos:
        st.info("Não há pedidos na fila de montagem.")
    else:
        pedidos.sort(key=lambda p: (p["status"] == "Finalizado", p["id"]))
        mapa = {
            f"Pedido #{p['id']} - {p['nome_cliente']} - {p['status']}": p
            for p in pedidos
        }
        escolha = st.selectbox("Selecione um pedido", list(mapa.keys()))
        pedido = mapa[escolha]

        st.subheader(f"Pedido #{pedido['id']}")
        st.write(f"**Cliente:** {pedido['nome_cliente']}")
        st.write(f"**Status:** {pedido['status']}")
        st.write(f"**Entrega:** {pedido['data_hora_entrega']}")
        st.write(f"**Buquê:** {pedido['variacao_buque']}")
        st.write(f"**Acessório:** {pedido['variacao_acessorio']}")
        st.write(f"**Quantidade:** {pedido['qtd_itens']}")
        st.write(f"**Mensagem do cartão:** {pedido['mensagem_cartao'] or 'Sem mensagem'}")
        st.write(f"**Endereço:** {pedido['endereco_entrega']}")


        if pedido["status"] == "Pendente":
            if st.button("Iniciar montagem"):
                sucesso, mensagem = banco.atualizar_status_pedido(pedido["id"], "Em progresso")
                if sucesso:
                    st.success(mensagem)
                    st.rerun()
                else:
                    st.error(mensagem)
        elif pedido["status"] == "Em progresso":
            if st.button("Finalizar pedido"):
                sucesso, mensagem = banco.atualizar_status_pedido(pedido["id"], "Finalizado")
                if sucesso:
                    st.success("Pedido finalizado e pronto para despacho.")
                    st.rerun()
                else:
                    st.error(mensagem)
        else:
            st.success("Este pedido já foi finalizado.")

else:
    st.warning("Tela não encontrada ou sem permissão de acesso.")
    if eh_admin:
        st.info("Selecione uma tela pelo menu lateral.")
    else:
        st.info("Seu usuário não possui acesso a esta tela.")