import sqlite3
import hashlib

def verificar_integridade():
    print("--- INICIANDO AUDITORIA DO BLOCKCHAIN ---")
    
    conn = sqlite3.connect('votos_seguros.db')
    cursor = conn.cursor()
    
    # Pegar todos os votos na ordem cronológica
    cursor.execute("SELECT id, candidato, timestamp, assinatura_digital, hash_anterior, hash_atual FROM votos ORDER BY id ASC")
    votos = cursor.fetchall()
    
    blockchain_valido = True
    
    for i, voto in enumerate(votos):
        id_voto = voto[0]
        candidato = voto[1]
        timestamp = voto[2]
        assinatura = voto[3]
        hash_ant_banco = voto[4]
        hash_atual_banco = voto[5]
        
        # 1. Verificar se o Hash Anterior bate com o Hash do voto passado
        if i == 0:
            # Primeiro voto (Genesis) deve ter hash anterior zerado/padrão
            if hash_ant_banco != "GENESIS_BLOCK_0000000000":
                print(f"[ERRO] Voto {id_voto}: Bloco Gênesis inválido!")
                blockchain_valido = False
        else:
            # Votos normais: Hash Anterior deve ser igual ao Hash Atual do voto passado
            hash_do_voto_passado = votos[i-1][5]
            if hash_ant_banco != hash_do_voto_passado:
                print(f"[CRÍTICO] QUEBRA DA CORRENTE NO ID {id_voto}!")
                print(f"   Esperado: {hash_do_voto_passado}")
                print(f"   Encontrado: {hash_ant_banco}")
                blockchain_valido = False

        # 2. Recalcular o Hash deste bloco para ver se não alteraram os dados
        conteudo = f"{candidato}{timestamp}{assinatura}{hash_ant_banco}".encode('utf-8')
        hash_calculado = hashlib.sha256(conteudo).hexdigest()
        
        if hash_calculado != hash_atual_banco:
            print(f"[FRAUDE] DADOS ADULTERADOS NO ID {id_voto}!")
            print(f"   O banco diz que o hash é: {hash_atual_banco}")
            print(f"   Mas o cálculo matemático dá: {hash_calculado}")
            print("   (Alguém mudou o nome do candidato ou o timestamp na mão?)")
            blockchain_valido = False
        else:
            print(f"[OK] Bloco {id_voto} íntegro.")

    if blockchain_valido:
        print("\n>>> RESULTADO: A ELEIÇÃO É 100% ÍNTEGRA. NENHUM DADO FOI ALTERADO. <<<")
    else:
        print("\n>>> RESULTADO: A ELEIÇÃO FOI FRAUDADA! O BANCO DE DADOS ESTÁ CORROMPIDO. <<<")

    conn.close()
    input("\nPressione ENTER para sair.")

if __name__ == "__main__":
    verificar_integridade()