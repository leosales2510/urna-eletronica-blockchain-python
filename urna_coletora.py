import cv2
from pyzbar.pyzbar import decode
import time
import winsound
import base64
import sqlite3
import datetime
import hashlib

# Criptografia ECC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization

print("--- URNA COLETORA COM BLOCKCHAIN (NÍVEL MÁXIMO) ---")

# 1. Configurar Banco de Dados (SQLite)
conn = sqlite3.connect('votos_seguros.db')
cursor = conn.cursor()

# Cria a tabela se não existir
# O campo 'hash_anterior' é o que cria a corrente (Blockchain)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS votos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidato TEXT,
        timestamp TEXT,
        assinatura_digital TEXT,
        hash_anterior TEXT,
        hash_atual TEXT
    )
''')
conn.commit()

# Carregar Chave Pública
try:
    with open("chave_publica.pem", "rb") as f:
        public_key = serialization.load_pem_public_key(f.read())
    print(">> Chave de Segurança Carregada.")
except:
    print("ERRO: Gere as chaves novas primeiro!")
    exit()

cap = cv2.VideoCapture(0)
cache_leitura = [] # Cache apenas para não ler o mesmo frame 2x seguidas

def beep(tipo):
    try:
        if tipo == "ok": winsound.Beep(2000, 150)
        else: winsound.Beep(500, 800)
    except: pass

def calcular_hash_bloco(candidato, timestamp, ass, hash_ant):
    # Cria uma "impressão digital" única deste voto misturado com o anterior
    conteudo = f"{candidato}{timestamp}{ass}{hash_ant}".encode('utf-8')
    return hashlib.sha256(conteudo).hexdigest()

def salvar_voto_seguro(candidato, assinatura_b64):
    timestamp = datetime.datetime.now().isoformat()
    
    # 1. Buscar o hash do último voto gravado (o "elo" anterior da corrente)
    cursor.execute("SELECT hash_atual FROM votos ORDER BY id DESC LIMIT 1")
    ultimo = cursor.fetchone()
    
    if ultimo:
        hash_anterior = ultimo[0]
    else:
        hash_anterior = "GENESIS_BLOCK_0000000000" # O primeiro elo
        
    # 2. Calcular o hash deste novo voto (elo atual)
    novo_hash = calcular_hash_bloco(candidato, timestamp, assinatura_b64, hash_anterior)
    
    # 3. Gravar tudo no banco
    cursor.execute("""
        INSERT INTO votos (candidato, timestamp, assinatura_digital, hash_anterior, hash_atual)
        VALUES (?, ?, ?, ?, ?)
    """, (candidato, timestamp, assinatura_b64, hash_anterior, novo_hash))
    
    conn.commit()
    print(f"   [DISK] Voto gravado e encadeado! Hash: {novo_hash[:10]}...")

print("Sistema pronto. Aponte o voto...")

while True:
    ret, frame = cap.read()
    if not ret: break

    decoded = decode(frame)

    for obj in decoded:
        # Desenho visual
        points = obj.polygon
        if len(points) == 4:
            pts = [(p.x, p.y) for p in points]
            for i in range(4):
                cv2.line(frame, pts[i], pts[(i+1)%4], (0, 255, 0), 3)

        raw_data = obj.data.decode('utf-8')
        
        if raw_data not in cache_leitura:
            print(f"\n>> PROCESSANDO: {raw_data[:15]}...")
            
            try:
                # Validação de Assinatura (Igual antes)
                if "|ASS:" not in raw_data: raise Exception("Formato Inválido")
                parts = raw_data.split("|ASS:")
                data_original = parts[0]
                signature_b64 = parts[1]
                
                signature = base64.b64decode(signature_b64)
                public_key.verify(signature, data_original.encode('utf-8'), ec.ECDSA(hashes.SHA256()))
                
                # Se chegou aqui, a assinatura é válida.
                # Agora verificamos se esse voto JÁ EXISTE no banco (proteção contra voto duplo real)
                cursor.execute("SELECT id FROM votos WHERE assinatura_digital = ?", (signature_b64,))
                if cursor.fetchone():
                    print("ALERTA: Este voto jå foi contabilizado no banco de dados!")
                    cv2.putText(frame, "VOTO DUPLICADO", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                    beep("erro")
                    cache_leitura.append(raw_data)
                    time.sleep(2)
                    continue

                print(">>> ASSINATURA VÁLIDA <<<")
                
                # Extrair nome e SALVAR COM BLOCKCHAIN
                nome = data_original.split("|N:")[1]
                salvar_voto_seguro(nome, signature_b64)
                
                beep("ok")
                cache_leitura.append(raw_data)
                
                cv2.putText(frame, f"CONFIRMADO: {nome}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                time.sleep(2)

            except Exception as e:
                print(f"ERRO: {e}")
                beep("erro")
                time.sleep(1)

    cv2.imshow("Urna Blockchain", frame)
    if cv2.waitKey(1) == 27: break

conn.close()
cap.release()
cv2.destroyAllWindows()