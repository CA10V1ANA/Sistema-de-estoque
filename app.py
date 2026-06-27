from flask import Flask, flash, redirect, render_template, request, url_for

from database import inicializar_banco
from estoque import (
    EstoqueInsuficiente,
    ProdutoNaoEncontrado,
    atualizar_quantidade,
    buscar_produto,
    cadastrar_produto,
    entrada_estoque,
    listar_produtos,
    produtos_com_estoque_baixo,
    saida_estoque,
)

app = Flask(__name__)
app.secret_key = "sistema-de-estoque-secret-key"


@app.route("/")
def index():
    produtos = listar_produtos()
    alertas = produtos_com_estoque_baixo()
    ids_em_alerta = {p["id"] for p in alertas}
    return render_template(
        "index.html", produtos=produtos, alertas=alertas, ids_em_alerta=ids_em_alerta
    )


@app.route("/produtos/novo", methods=["GET", "POST"])
def novo_produto():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        try:
            quantidade = int(request.form.get("quantidade", 0))
            quantidade_minima = int(request.form.get("quantidade_minima", 0))
            preco = float(request.form.get("preco", "0").replace(",", "."))
            if not nome:
                raise ValueError("O nome do produto é obrigatório.")
            if quantidade < 0 or quantidade_minima < 0 or preco < 0:
                raise ValueError("Os valores não podem ser negativos.")
        except ValueError as erro:
            flash(f"Erro: {erro}", "error")
            return render_template("produto_form.html", form=request.form)

        cadastrar_produto(nome, quantidade, quantidade_minima, preco)
        flash(f"Produto '{nome}' cadastrado com sucesso.", "success")
        return redirect(url_for("index"))

    return render_template("produto_form.html", form={})


@app.route("/estoque/entrada/<int:produto_id>", methods=["GET", "POST"])
def entrada(produto_id):
    try:
        produto = buscar_produto(produto_id)
    except ProdutoNaoEncontrado as erro:
        flash(str(erro), "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        try:
            quantidade = int(request.form.get("quantidade", 0))
            entrada_estoque(produto_id, quantidade)
            flash(
                f"Entrada de {quantidade} unidade(s) registrada para '{produto['nome']}'.",
                "success",
            )
            return redirect(url_for("index"))
        except (ValueError, ProdutoNaoEncontrado) as erro:
            flash(f"Erro: {erro}", "error")

    return render_template("movimento_form.html", produto=produto, tipo="entrada")


@app.route("/estoque/saida/<int:produto_id>", methods=["GET", "POST"])
def saida(produto_id):
    try:
        produto = buscar_produto(produto_id)
    except ProdutoNaoEncontrado as erro:
        flash(str(erro), "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        try:
            quantidade = int(request.form.get("quantidade", 0))
            saida_estoque(produto_id, quantidade)
            flash(
                f"Saída de {quantidade} unidade(s) registrada para '{produto['nome']}'.",
                "success",
            )
            return redirect(url_for("index"))
        except (ValueError, ProdutoNaoEncontrado, EstoqueInsuficiente) as erro:
            flash(f"Erro: {erro}", "error")

    return render_template("movimento_form.html", produto=produto, tipo="saida")


@app.route("/produtos/<int:produto_id>/atualizar", methods=["GET", "POST"])
def atualizar(produto_id):
    try:
        produto = buscar_produto(produto_id)
    except ProdutoNaoEncontrado as erro:
        flash(str(erro), "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        try:
            nova_quantidade = int(request.form.get("quantidade", 0))
            atualizar_quantidade(produto_id, nova_quantidade)
            flash(
                f"Quantidade de '{produto['nome']}' atualizada para {nova_quantidade}.",
                "success",
            )
            return redirect(url_for("index"))
        except (ValueError, ProdutoNaoEncontrado) as erro:
            flash(f"Erro: {erro}", "error")

    return render_template("atualizar_form.html", produto=produto)


if __name__ == "__main__":
    inicializar_banco()
    app.run(host="0.0.0.0", port=5000, debug=True)
