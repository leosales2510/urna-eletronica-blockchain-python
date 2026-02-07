import sqlite3
import os

def totalizar_votos():
    # Limpa a tela para dar destaque
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("="*50)
    print("       RESULTADO OFICIAL DA ELEIÇÃO")
    print("="*50)

    if not os.path.exists('votos_seguros.db'):
        print("ERRO: O arquivo 'votos_seguros.db' não existe.")
        print("Rode a urna_coletora.py primeiro!")
        return

    conn = sqlite3.connect('votos_seguros.db')
    cursor = conn.cursor()

    # Query SQL para contar os votos agrupados por candidato
    cursor.execute("""
        SELECT candidato, COUNT(*) as total 
        FROM votos 
        GROUP BY candidato 
        ORDER BY total DESC
    """)
    
    resultados = cursor.fetchall()
    
    if not resultados:
        print("Nenhum voto computado ainda.")
        return

    print(f"{'CANDIDATO':<20} | {'VOTOS':<10}")
    print("-" * 35)

    total_geral = 0
    vencedor_nome = ""
    vencedor_votos = -1

    for candidato, votos in resultados:
        print(f"{candidato:<20} | {votos:<10}")
        total_geral += votos
        
        # Lógica simples para definir o vencedor (primeiro da lista já que ordenamos DESC)
        if votos > vencedor_votos:
            vencedor_votos = votos
            vencedor_nome = candidato

    print("-" * 35)
    print(f"TOTAL DE VOTOS: {total_geral}")
    print("="*50)
    print(f"🏆 VENCEDOR: {vencedor_nome.upper()} 🏆")
    print("="*50)
    
    conn.close()
    input("\nPressione ENTER para sair...")

if __name__ == "__main__":
    totalizar_votos()