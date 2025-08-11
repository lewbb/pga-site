import sqlite3

def criar_banco():
    conn = sqlite3.connect('usuarios.db')
    c = conn.cursor()

    # Cria a tabela se não existir (com colunas básicas)
    c.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL
        )
    ''')

    conn.commit()

    # Verifica colunas existentes
    c.execute("PRAGMA table_info(usuarios)")
    colunas = [col[1] for col in c.fetchall()]

    # Adiciona colunas que faltam
    if 'nome' not in colunas:
        c.execute("ALTER TABLE usuarios ADD COLUMN nome TEXT")
        print("Coluna 'nome' adicionada.")
    if 'email' not in colunas:
        c.execute("ALTER TABLE usuarios ADD COLUMN email TEXT")
        print("Coluna 'email' adicionada.")
    if 'foto' not in colunas:
        c.execute("ALTER TABLE usuarios ADD COLUMN foto TEXT")
        print("Coluna 'foto' adicionada.")

    conn.commit()
    conn.close()

    from werkzeug.security import generate_password_hash
import sqlite3

def atualizar_senha_hash(usuario, nova_senha):
    senha_hash = generate_password_hash(nova_senha)
    conn = sqlite3.connect('usuarios.db')
    c = conn.cursor()
    c.execute("UPDATE usuarios SET senha = ? WHERE usuario = ?", (senha_hash, usuario))
    conn.commit()
    conn.close()
    print(f"Senha do usuário '{usuario}' atualizada para hash.")

if __name__ == "__main__":
    criar_banco()
    print("Banco atualizado com sucesso!")
    # Atualize a senha do admin para '1234' (por exemplo)
    atualizar_senha_hash('admin', '1234')


if __name__ == "__main__":
    criar_banco()
    print("Banco atualizado com sucesso!")
