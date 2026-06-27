from database import conectar


class ProdutoNaoEncontrado(Exception):
    pass


class EstoqueInsuficiente(Exception):
    pass


def cadastrar_produto(nome, quantidade, quantidade_minima, preco):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO produtos (nome, quantidade, quantidade_minima, preco) "
        "VALUES (?, ?, ?, ?)",
        (nome, quantidade, quantidade_minima, preco),
    )
    conn.commit()
    produto_id = cursor.lastrowid
    conn.close()
    return produto_id


def buscar_produto(produto_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,))
    produto = cursor.fetchone()
    conn.close()
    if produto is None:
        raise ProdutoNaoEncontrado(f"Produto com id {produto_id} não existe.")
    return produto


def listar_produtos():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM produtos ORDER BY nome")
    produtos = cursor.fetchall()
    conn.close()
    return produtos


def entrada_estoque(produto_id, quantidade):
    if quantidade <= 0:
        raise ValueError("A quantidade de entrada deve ser maior que zero.")
    buscar_produto(produto_id)
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE produtos SET quantidade = quantidade + ? WHERE id = ?",
        (quantidade, produto_id),
    )
    cursor.execute(
        "INSERT INTO movimentos (produto_id, tipo, quantidade) VALUES (?, 'entrada', ?)",
        (produto_id, quantidade),
    )
    conn.commit()
    conn.close()


def saida_estoque(produto_id, quantidade):
    if quantidade <= 0:
        raise ValueError("A quantidade de saída deve ser maior que zero.")
    produto = buscar_produto(produto_id)
    if produto["quantidade"] < quantidade:
        raise EstoqueInsuficiente(
            f"Estoque insuficiente para '{produto['nome']}'. "
            f"Disponível: {produto['quantidade']}, solicitado: {quantidade}."
        )
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE produtos SET quantidade = quantidade - ? WHERE id = ?",
        (quantidade, produto_id),
    )
    cursor.execute(
        "INSERT INTO movimentos (produto_id, tipo, quantidade) VALUES (?, 'saida', ?)",
        (produto_id, quantidade),
    )
    conn.commit()
    conn.close()


def atualizar_quantidade(produto_id, nova_quantidade):
    if nova_quantidade < 0:
        raise ValueError("A quantidade não pode ser negativa.")
    buscar_produto(produto_id)
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE produtos SET quantidade = ? WHERE id = ?",
        (nova_quantidade, produto_id),
    )
    conn.commit()
    conn.close()


def produtos_com_estoque_baixo():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM produtos WHERE quantidade <= quantidade_minima ORDER BY nome"
    )
    produtos = cursor.fetchall()
    conn.close()
    return produtos
