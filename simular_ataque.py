import sqlite3

def hackear_urna():
    print("--- INICIANDO ATAQUE CIBERNÉTICO ---")
    conn = sqlite3.connect('votos_seguros.db')
    cursor = conn.cursor()
    
    # Tenta pegar o primeiro voto
    cursor.execute("SELECT id, candidato FROM votos WHERE id=1")
    voto = cursor.fetchone()
    
    if not voto:
        print("Não há votos para hackear. Gere votos primeiro!")
        return

    nome_atual = voto[1]
    novo_nome = "HACKER_VENCEU"
    
    print(f"Alvo encontrado: Voto ID 1 é para '{nome_atual}'")
    print(f"Alterando banco de dados na força bruta para '{novo_nome}'...")
    
    # O comando SQL update altera o dado, mas NÃO altera o hash (assinatura)
    cursor.execute("UPDATE votos SET candidato = ? WHERE id = 1", (novo_nome,))
    conn.commit()
    
    print("Sucesso! O banco de dados foi alterado.")
    print("Agora rode o 'auditor_blockchain.py' para ver se o sistema detecta.")
    
    conn.close()

if __name__ == "__main__":
    hackear_urna()