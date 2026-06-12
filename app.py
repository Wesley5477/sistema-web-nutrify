from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import mysql.connector
import os
import json
from mysql.connector import Error
from datetime import datetime
from flask_mail import Mail, Message



app = Flask(__name__)
app.secret_key = 'dev-secret-key'

MYSQL_HOST = 'localhost'
MYSQL_USER = 'root'
MYSQL_PASSWORD = ''
MYSQL_DATABASE = 'cadastro_db'


def criar_banco_e_tabela():
    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD
        )

        cursor = conn.cursor()

        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_DATABASE}")
        cursor.execute(f"USE {MYSQL_DATABASE}")

        cursor.execute("""
          CREATE TABLE IF NOT EXISTS cadastro (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nome VARCHAR(100) NOT NULL,
        email VARCHAR(150) NOT NULL UNIQUE,
        senha VARCHAR(100) NOT NULL
            )
        """)

        cursor.execute("""
          CREATE TABLE IF NOT EXISTS produtos (
        id INT PRIMARY KEY,
        nome VARCHAR(255) NOT NULL,
        marca VARCHAR(100) NOT NULL,
        marca_slug VARCHAR(100) NOT NULL,
        descricao TEXT,
        preco DECIMAL(10,2) NOT NULL,
        imagem VARCHAR(255),
        anvisa_registrado BOOLEAN DEFAULT TRUE,
        anvisa_statement VARCHAR(255),
        evidence TEXT
    )
""")

        conn.commit()
        cursor.close()
        conn.close()

        print("Banco e tabela criados/conectados com sucesso.")

    except Error as e:
        print(f"Erro ao criar banco/tabela: {e}")


def salvar_produtos():
    conn = get_db_connection()

    if not conn:
        return

    cursor = conn.cursor()

    for p in PRODUCTS:

        cursor.execute("""
        INSERT IGNORE INTO produtos
        (
            id,
            nome,
            marca,
            marca_slug,
            descricao,
            preco,
            imagem,
            anvisa_registrado,
            anvisa_statement,
            evidence
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            p['id'],
            p['name'],
            p['brand'],
            p['brand_slug'],
            p['desc'],
            p['price'],
            p['image'],
            p['anvisa_registered'],
            p['anvisa_statement'],
            json.dumps(p['evidence'])
        ))

    conn.commit()

    cursor.close()
    conn.close()

    print("Produtos cadastrados!")
    

def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        return conn
    except Error as e:
        print(f"Erro de conexão: {e}")
        return None


criar_banco_e_tabela()


@app.context_processor
def inject_current_year():
    return {'current_year': datetime.now().year}

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True

app.config['MAIL_USERNAME'] = 'wesleygabriel090807@gmail.com'
app.config['MAIL_PASSWORD'] = 'efhb wayk ckub yykn'
app.config['MAIL_DEFAULT_SENDER'] = (
    'NutriFy',
    'wesleygabriel090807@gmail.com'
)
mail = Mail(app)

PRODUCTS = [
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Growth Supplements', 'brand_slug': 'growth-supplements', 'desc': 'Creatina Growth Supplements 250g, monohidratada para força e recuperação.', 'id': 1, 'image': 'images/Growth/creatina-monohidratada-250g-growth-supplements.png', 'name': 'Creatina Monohidratada 250g Growth Supplements', 'price': 59.9, 'evidence': ['Monohidratada premium', 'Auxilia no ganho de força', 'Excelente custo-benefício']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Dark Lab', 'brand_slug': 'dark-lab', 'desc': 'Creatina Dark Lab 300g, monohidratada e pura para força e resistência.', 'id': 2, 'image': 'images/Dark Lab/creatina-monohidratada-300g-dark-lab.png', 'name': 'Creatina Monohidratada 300g Dark Lab', 'price': 64.9, 'evidence': ['Creatina pura', 'Auxilia na resistência', 'Boa opção para treinos intensos']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Hardcore', 'brand_slug': 'hardcore', 'desc': 'Creatina Hardcore 150g monohidratada para força, resistência e desempenho.', 'id': 3, 'image': 'images/Hardcore/creatina-monohidratada-150g-hardcore.png', 'name': 'Creatina Monohidratada 150g Hardcore', 'price': 49.9, 'evidence': ['Auxilia no desempenho', 'Melhora a força muscular', 'Embalagem prática']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Dux', 'brand_slug': 'dux', 'desc': 'Creatina Dux 100g com Creapure® de alta pureza.', 'id': 4, 'image': 'images/Dux/creatina-creapure-100g-dux.png', 'name': 'Creatina Creapure 100g Dux', 'price': 69.9, 'evidence': ['Matéria-prima Creapure®', 'Alta pureza', 'Qualidade premium']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Growth Supplements', 'brand_slug': 'growth-supplements', 'desc': 'Whey concentrado Growth Supplements 1kg.', 'id': 5, 'image': 'images/Growth/whey-protein-concentrado-1kg-growth-supplements.png', 'name': 'Whey Protein Concentrado 1kg Growth Supplements', 'price': 119.9, 'evidence': ['Alto teor de proteína', 'Auxilia no ganho muscular', 'Ótimo custo-benefício']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Growth Supplements', 'brand_slug': 'growth-supplements', 'desc': 'Creatina Growth Supplements 100g com Creapure®.', 'id': 6, 'image': 'images/Growth/creatina-creapure-100g-growth-supplements.png', 'name': 'Creatina Creapure 100g Growth Supplements', 'price': 64.9, 'evidence': ['Creapure® original', 'Alta qualidade', 'Boa absorção']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Growth Supplements', 'brand_slug': 'growth-supplements', 'desc': 'Creatina Growth Supplements 100g monohidratada.', 'id': 7, 'image': 'images/Growth/creatina-monohidratada-100g-growth-supplements.png', 'name': 'Creatina Monohidratada 100g Growth Supplements', 'price': 39.9, 'evidence': ['Monohidratada', 'Preço acessível', 'Ideal para iniciar o uso']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Growth Supplements', 'brand_slug': 'growth-supplements', 'desc': 'Creatina Growth Supplements 500g.', 'id': 8, 'image': 'images/Growth/creatina-monohidratada-500g-growth-supplements.png', 'name': 'Creatina Monohidratada 500g Growth Supplements', 'price': 109.9, 'evidence': ['Maior quantidade', 'Bom rendimento', 'Auxilia na força']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Growth Supplements', 'brand_slug': 'growth-supplements', 'desc': 'Creatina Growth Supplements 1kg.', 'id': 9, 'image': 'images/Growth/creatina-monohidratada-1kg-growth-supplements.png', 'name': 'Creatina Monohidratada 1kg Growth Supplements', 'price': 189.9, 'evidence': ['Embalagem econômica', 'Alta durabilidade', 'Ideal para uso contínuo']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Growth Supplements', 'brand_slug': 'growth-supplements', 'desc': 'Kit Creatina Creapure 500g Growth Supplements.', 'id': 10, 'image': 'images/Growth/kit-creatina-creapure-500g-growth-supplements.png', 'name': 'Kit Creatina Creapure 500g Growth Supplements', 'price': 149.9, 'evidence': ['Kit completo', 'Creapure® de alta pureza', 'Excelente rendimento']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Growth Supplements', 'brand_slug': 'growth-supplements', 'desc': 'Edição especial da creatina Growth Supplements.', 'id': 11, 'image': 'images/Growth/creatina-monohidratada-250g-growth-supplements-alt.png', 'name': 'Creatina Monohidratada 250g Growth Supplements - Edição Especial', 'price': 74.9, 'evidence': ['Edição especial', 'Monohidratada premium', 'Marca confiável']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Dux', 'brand_slug': 'dux', 'desc': 'Whey concentrado Dux 900g.', 'id': 12, 'image': 'images/Dux/whey-protein-concentrado-900g-dux.png', 'name': 'Whey Protein Concentrado 900g Dux', 'price': 129.9, 'evidence': ['Alto teor proteico', 'Boa dissolução', 'Auxilia na recuperação muscular']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Dux', 'brand_slug': 'dux', 'desc': 'Creatina Dux 300g com Creapure®.', 'id': 13, 'image': 'images/Dux/creatina-creapure-300g-dux.png', 'name': 'Creatina Creapure 300g Dux', 'price': 84.9, 'evidence': ['Creapure®', 'Alta pureza', 'Auxilia no desempenho físico']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Dux', 'brand_slug': 'dux', 'desc': 'Whey isolado Dux 900g.', 'id': 14, 'image': 'images/Dux/whey-protein-isolado-900g-dux.png', 'name': 'Whey Protein Isolado 900g Dux', 'price': 159.9, 'evidence': ['Proteína isolada', 'Baixo teor de gordura', 'Absorção rápida']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Darkness', 'brand_slug': 'darkness', 'desc': 'Darkness Whey concentrado 900g.', 'id': 15, 'image': 'images/Darkness/whey-protein-concentrado-dark-whey.png', 'name': 'Whey Protein Concentrado 900g Darkness', 'price': 139.9, 'evidence': ['Alto teor de proteína', 'Sabor intenso', 'Auxilia no ganho muscular']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Darkness', 'brand_slug': 'darkness', 'desc': 'Creatina Darkness 100g com Creapure®.', 'id': 16, 'image': 'images/Darkness/creatina-creapure-100g-darkness.png', 'name': 'Creatina Creapure 100g Darkness', 'price': 69.9, 'evidence': ['Creapure®', 'Alta pureza', 'Boa para força e explosão']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Dark Lab', 'brand_slug': 'dark-lab', 'desc': 'Whey Dark Lab concentrado e isolado.', 'id': 17, 'image': 'images/Dark Lab/whey-protein-concentrado-isolado-dark-lab.png', 'name': 'Whey Protein Concentrado e Isolado Dark Lab', 'price': 134.9, 'evidence': ['Blend de proteínas', 'Concentrado e isolado', 'Auxilia na recuperação']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Dark Lab', 'brand_slug': 'dark-lab', 'desc': 'Pré-Treino Venom Underground 300g Dark Lab.', 'id': 18, 'image': 'images/Dark Lab/venom-underground-300g-dark-lab.png', 'name': 'Pré-Treino Venom Underground 300g Dark Lab', 'price': 89.9, 'evidence': ['Aumento de energia', 'Maior foco nos treinos', 'Melhora o desempenho físico']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Max Titanium', 'brand_slug': 'max-titanium', 'desc': 'Top Whey 3W Max Titanium 900g.', 'id': 19, 'image': 'images/Max Titanium/top-whey-3w-900g-max-titanium.png', 'name': 'Top Whey 3W 900g Max Titanium - Chocolate', 'price': 159.9, 'evidence': ['3 tipos de proteína', 'Sabor chocolate', 'Auxilia na hipertrofia']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Max Titanium', 'brand_slug': 'max-titanium', 'desc': 'Creatina Max Titanium 300g.', 'id': 20, 'image': 'images/Max Titanium/creatina-monohidratada-300g-max-titanium.png', 'name': 'Creatina 300g Max Titanium', 'price': 78.9, 'evidence': ['Creatina monohidratada', 'Auxilia no ganho de força', 'Marca reconhecida']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Max Titanium', 'brand_slug': 'max-titanium', 'desc': 'Pré-treino Horus 300g Max Titanium.', 'id': 21, 'image': 'images/Max Titanium/horus-pre-treino-300g-cotton-candy-max-titanium.png', 'name': 'Horus Pré-Treino 300g Max Titanium - Cotton Candy', 'price': 99.9, 'evidence': ['Mais energia no treino', 'Sabor Cotton Candy', 'Auxilia no foco']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Max Titanium', 'brand_slug': 'max-titanium', 'desc': 'Pré-treino Egide 300g Max Titanium.', 'id': 22, 'image': 'images/Max Titanium/egide-pre-workout-300g-frutas-silvestres-max-titanium.png', 'name': 'Egide Pre-Workout 300g Max Titanium - Frutas Silvestres', 'price': 94.9, 'evidence': ['Aumento de disposição', 'Sabor frutas silvestres', 'Melhora a performance']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Hardcore', 'brand_slug': 'hardcore', 'desc': 'Creatina Hardcore 300g.', 'id': 23, 'image': 'images/Hardcore/creatina-monohidratada-300g-hardcore.png', 'name': 'Creatina Hardcore 300g', 'price': 79.9, 'evidence': ['Monohidratada', 'Auxilia na força', 'Boa quantidade por embalagem']},
    {'anvisa_authenticity': True, 'anvisa_registered': True, 'anvisa_statement': 'Registro ANVISA: verificado.', 'brand': 'Hardcore', 'brand_slug': 'hardcore', 'desc': 'Whey Baunilha Hardcore 900g.', 'id': 24, 'image': 'images/Hardcore/whey-baunilha-900g-hardcore.png', 'name': 'Whey Baunilha 900g Hardcore', 'price': 149.9, 'evidence': ['Sabor baunilha', 'Alto teor de proteína', 'Auxilia na recuperação muscular']}
]

salvar_produtos()

def get_product(product_id):
    return next((p for p in PRODUCTS if p['id'] == product_id), None)


def get_brands():
    brands = {}

    for p in PRODUCTS:
        slug = p['brand_slug']

        brand = brands.setdefault(slug, {
            'brand': p['brand'],
            'brand_slug': slug,
            'products_count': 0,
            'trustworthy': False
        })

        brand['products_count'] += 1

        if p.get('anvisa_authenticity'):
            brand['trustworthy'] = True

    return list(brands.values())

def enviar_email(destinatario, pedido, total, items):
    lista_produtos = ""

    for item in items:
        lista_produtos += f"- {item['name']} | R$ {item['price']:.2f}\n"

    msg = Message(
        subject=f"Nota Fiscal NutriFy - Pedido {pedido}",
        recipients=[destinatario]
    )

    msg.body = f"""
Olá!

Sua compra foi realizada com sucesso.

NOTA FISCAL - NUTRIFY

Pedido: {pedido}

Produtos comprados:
{lista_produtos}

Valor Total: R$ {total:.2f}

Obrigado por comprar na NutriFy.
"""

    mail.send(msg)
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/cadastro", methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        senha = request.form.get('senha')

        conn = get_db_connection()

        if conn:
            cursor = conn.cursor()

            try:
                cursor.execute(
                    "INSERT INTO cadastro (nome, email, senha) VALUES (%s, %s, %s)",
                    (nome, email, senha)
           
               )

                conn.commit()
                return redirect(url_for('login'))

            except Error as e:
                print("Erro ao cadastrar:", e)
                return render_template("cadastro.html", erro="Email já cadastrado.")

            finally:
                cursor.close()
                conn.close()

        return render_template("cadastro.html", erro="Erro ao cadastrar.")

    return render_template("cadastro.html")


@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        senha = request.form.get('senha')

        conn = get_db_connection()

        if conn:
            cursor = conn.cursor(dictionary=True)

            cursor.execute(
                "SELECT * FROM cadastro WHERE email = %s AND senha = %s",
                (email, senha)
            )

            user = cursor.fetchone()

            cursor.close()
            conn.close()

            if user:
                session['user_id'] = user['id']
                session['user_name'] = user['nome']
                session['user_email'] = user['email']
                return redirect(url_for('home'))

            return render_template("login.html", erro="Email ou senha incorretos.")

    return render_template("login.html")

@app.route("/excluir-conta", methods=["POST"])
def excluir_conta():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    if conn:
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM cadastro WHERE id = %s",
            (session["user_id"],)
        )

        conn.commit()

        cursor.close()
        conn.close()

    session.clear()

    return redirect(url_for("cadastro"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('cadastro'))


@app.route("/sobre")
def sobre():
    return render_template("sobre.html")


@app.route("/produtos")
def produtos():
    return marcas()


@app.route("/perfil")
def perfil():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("perfil.html")

@app.route("/marcas")
def marcas():
    brands = [b for b in get_brands() if b['trustworthy']]
    return render_template("marcas.html", brands=brands)

@app.route("/teste-email")
def teste_email():
    try:
        msg = Message(
            subject="Teste NutriFy",
            recipients=["wesleygabriel090807@gmail.com"]
        )

        msg.body = "Teste de envio do NutriFy."

        mail.send(msg)

        return "Email enviado com sucesso!"

    except Exception as e:
        return f"ERRO: {e}"
@app.route("/finalizar-compra", methods=["POST"])
def finalizar_compra():

    cart_ids = session.get('cart', [])

    if not cart_ids:
        flash("Seu carrinho está vazio.", "error")
        return redirect(url_for("cart_view"))

    items = [
        get_product(i)
        for i in cart_ids
        if get_product(i)
    ]

    total = sum(item['price'] for item in items)

    conn = get_db_connection()

    if not conn:
        flash("Erro ao conectar ao banco.", "error")
        return redirect(url_for("cart_view"))

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT nome, email FROM cadastro WHERE id = %s",
        (session["user_id"],)
    )

    usuario = cursor.fetchone()

    cursor.close()
    conn.close()

    pedido = datetime.now().strftime("%Y%m%d%H%M%S")

    try:
        enviar_email(
            usuario["email"],
            pedido,
            total,
            items
        )
    except Exception as e:
        print("Erro ao enviar email:", e)

    session["cart"] = []
    session.modified = True

    flash(
        f"Compra realizada! Nota fiscal enviada para {usuario['email']}",
        "success"
    )

    return redirect(url_for("home"))
    
    

@app.route("/marca/<brand_slug>")
def marca(brand_slug):
    filtered = [p for p in PRODUCTS if p.get('brand_slug') == brand_slug]

    if not filtered:
        return render_template("marca.html", brand_name=brand_slug, products=[]), 404

    brand_name = filtered[0].get('brand')
    return render_template("marca.html", brand_name=brand_name, products=filtered)


@app.route('/add-to-cart/<int:product_id>')
def add_to_cart(product_id):
    prod = get_product(product_id)

    if not prod:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                "success": False,
                "message": "Produto não encontrado."
            }), 404

        flash("Produto não encontrado.", "error")
        return redirect(url_for('produtos'))

    cart = session.get('cart', [])
    cart.append(product_id)

    session['cart'] = cart
    session.modified = True

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            "success": True,
            "message": f"{prod['name']} foi adicionado ao carrinho!"
        })

    flash(f"{prod['name']} foi adicionado ao carrinho!", "success")
    return redirect(request.referrer or url_for('cart_view'))

@app.route("/cart")
def cart_view():
    cart_ids = session.get('cart', [])
    items = [get_product(i) for i in cart_ids if get_product(i)]
    total = sum(p['price'] for p in items)

    return render_template("carrinho.html", items=items, total=total)


@app.route('/remove-from-cart/<int:item_index>', methods=['POST'])
def remove_from_cart(item_index):
    cart = session.get('cart', [])

    if 0 <= item_index < len(cart):
        product_id = cart[item_index]
        prod = get_product(product_id)

        cart.pop(item_index)

        session['cart'] = cart
        session.modified = True

        message = (
            f"{prod['name']} foi removido do carrinho."
            if prod else
            "Produto removido do carrinho."
        )

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                "success": True,
                "message": message
            })

        flash(message, "success")
        return redirect(url_for('cart_view'))

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            "success": False,
            "message": "Produto não encontrado no carrinho."
        }), 404

    flash("Produto não encontrado no carrinho.", "error")
    return redirect(url_for('cart_view'))

@app.route("/avaliacoes")
def avaliacoes():
    from collections import defaultdict

    brands = defaultdict(list)

    for p in PRODUCTS:
        brands[p['brand']].append(p)

    brands_list = sorted(brands.items())

    return render_template("certificacoes.html", brands=brands_list)

@app.before_request
def verificar_login():
    paginas_livres = [
        'login',
        'cadastro',
        'static'
    ]

    if request.endpoint in paginas_livres:
        return

    if 'user_id' not in session:
        return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(debug=True)
    