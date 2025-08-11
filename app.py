from flask import Flask, render_template, redirect, url_for, request, session, flash, make_response
from werkzeug.security import generate_password_hash, check_password_hash
import os

from database import (
    criar_banco, adicionar_usuario, obter_dados_usuario,
    atualizar_usuario, atualizar_senha, atualizar_foto
)

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta_aqui'

UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Cria o banco ao iniciar a aplicação
criar_banco()


@app.route('/')
def raiz():
    # Se já tem sessão ou cookie válido, vai direto pra home
    if 'usuario' in session:
        return redirect(url_for('home'))
    usuario_cookie = request.cookies.get('usuario')
    if usuario_cookie:
        session['usuario'] = usuario_cookie
        return redirect(url_for('home'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form['usuario']
        senha = request.form['senha']
        lembrar = request.form.get('lembrar')  # checkbox no HTML

        user = obter_dados_usuario(usuario)

        if user and check_password_hash(user['senha'], senha):
            session['usuario'] = usuario

            resp = make_response(redirect(url_for('home')))
            # Se marcou lembrar, cria cookie por 30 dias
            if lembrar:
                resp.set_cookie('usuario', usuario, max_age=60*60*24*30)
            return resp
        else:
            erro = 'Usuário ou senha incorretos.'
            return render_template('login.html', erro=erro)

    return render_template('login.html')


@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        usuario = request.form['usuario']
        senha = request.form['senha']
        confirmar_senha = request.form['confirmar_senha']

        if senha != confirmar_senha:
            erro = 'As senhas não coincidem.'
            return render_template('cadastro.html', erro=erro)

        senha_hash = generate_password_hash(senha)
        sucesso = adicionar_usuario(usuario, senha_hash, nome=usuario, email='')

        if sucesso:
            flash('Usuário cadastrado com sucesso! Faça login.', 'success')
            return redirect(url_for('login'))
        else:
            erro = 'Usuário já existe.'
            return render_template('cadastro.html', erro=erro)

    return render_template('cadastro.html')


@app.route('/logout')
def logout():
    session.pop('usuario', None)
    resp = make_response(redirect(url_for('login')))
    resp.delete_cookie('usuario')  # remove cookie de lembrar
    flash('Você saiu da sessão.', 'success')
    return resp


@app.route('/home')
def home():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    dados = obter_dados_usuario(session['usuario'])
    return render_template('home.html', usuario=dados)


@app.route('/areas')
def areas():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    lista_areas = [
        "Recursos Humanos",
        "Financeiro",
        "Tecnologia da Informação",
        "Marketing",
        "CSC",
        "Compras"
    ]
    return render_template('areas.html', areas=lista_areas)


@app.route('/perfil', methods=['GET', 'POST'])
def perfil():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    usuario = session['usuario']
    dados = obter_dados_usuario(usuario)

    if request.method == 'POST':
        nome = request.form.get('nome', '')
        email = request.form.get('email', '')
        senha = request.form.get('senha', '')
        foto = request.files.get('foto')

        atualizar_usuario(usuario, nome, email)

        if senha:
            senha_hash = generate_password_hash(senha)
            atualizar_senha(usuario, senha_hash)

        if foto and foto.filename != '':
            filename = f"user_{dados['id']}.png"
            caminho = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            foto.save(caminho)
            atualizar_foto(usuario, filename)

        flash('Perfil atualizado com sucesso!', 'success')
        return redirect(url_for('perfil'))

    return render_template('perfil.html', usuario=dados)


@app.route('/areas/<nome_area>')
def conteudo_area(nome_area):
    videos_por_area = {
        "Recursos Humanos": [
            {"titulo": "Treinamento RH - Como contratar bem", "url": "https://www.youtube.com/embed/xxxxxxxx"},
        ],
        "Financeiro": [
            {"titulo": "Controle financeiro básico", "url": "https://www.youtube.com/embed/yyyyyyyy"},
        ],
        "Tecnologia da Informação": [
            {"titulo": "Introdução a Python", "url": "https://www.youtube.com/embed/zzzzzzzz"},
        ],
        "Marketing": [
            {"titulo": "Marketing Digital para iniciantes", "url": "https://www.youtube.com/embed/aaaaaaaa"},
        ],
        "CSC": [
            {"titulo": "Como funciona o CSC", "url": "https://www.youtube.com/embed/bbbbbbbb"},
        ],
        "Compras": [
            {"titulo": "Compras corporativas", "url": "https://www.youtube.com/embed/cccccccc"},
        ]
    }
    videos = videos_por_area.get(nome_area, [])
    return render_template('conteudo_area.html', nome_area=nome_area, videos=videos)


if __name__ == "__main__":
    app.run(debug=True)
