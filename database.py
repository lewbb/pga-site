import sqlite3

def criar_banco():
    conn = sqlite3.connect('usuarios.db')
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            nome TEXT,
            email TEXT,
            foto TEXT
        )
    ''')

    conn.commit()
    conn.close()

def adicionar_usuario(usuario, senha, nome='', email=''):
    conn = sqlite3.connect('usuarios.db')
    c = conn.cursor()
    try:
        c.execute('INSERT INTO usuarios (usuario, senha, nome, email) VALUES (?, ?, ?, ?)', (usuario, senha, nome, email))
        conn.commit()
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()
    return True

def verificar_usuario(usuario, senha_hash):
    # Verifica o hash da senha armazenada para o usuário
    conn = sqlite3.connect('usuarios.db')
    c = conn.cursor()
    c.execute('SELECT senha FROM usuarios WHERE usuario = ?', (usuario,))
    row = c.fetchone()
    conn.close()
    if row:
        return row[0] == senha_hash  # A comparação de hash deve ser feita fora daqui usando check_password_hash
    return False

def obter_dados_usuario(usuario):
    conn = sqlite3.connect('usuarios.db')
    c = conn.cursor()
    c.execute('SELECT id, usuario, senha, nome, email, foto FROM usuarios WHERE usuario = ?', (usuario,))
    row = c.fetchone()
    conn.close()
    if row:
        return {
            'id': row[0],
            'usuario': row[1],
            'senha': row[2],
            'nome': row[3],
            'email': row[4],
            'foto': row[5]
        }
    return None

def atualizar_usuario(usuario, nome, email):
    conn = sqlite3.connect('usuarios.db')
    c = conn.cursor()
    c.execute('UPDATE usuarios SET nome = ?, email = ? WHERE usuario = ?', (nome, email, usuario))
    conn.commit()
    conn.close()

def atualizar_senha(usuario, nova_senha):
    conn = sqlite3.connect('usuarios.db')
    c = conn.cursor()
    c.execute('UPDATE usuarios SET senha = ? WHERE usuario = ?', (nova_senha, usuario))
    conn.commit()
    conn.close()

def atualizar_foto(usuario, nome_arquivo_foto):
    conn = sqlite3.connect('usuarios.db')
    c = conn.cursor()
    c.execute('UPDATE usuarios SET foto = ? WHERE usuario = ?', (nome_arquivo_foto, usuario))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    criar_banco()
