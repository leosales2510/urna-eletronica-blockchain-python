import os
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization

def criar_chaves_ecc():
    print("--- GERANDO CHAVES DE CURVA ELÍPTICA (ECC) ---")
    print("Isso vai gerar QR Codes muito mais limpos e fáceis de ler.")

    # 1. Gerar chave privada (Curva SECP256R1 - Padrão moderno)
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()

    # 2. Salvar Chave Privada
    with open("chave_privada.pem", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))
    
    # 3. Salvar Chave Pública
    with open("chave_publica.pem", "wb") as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))

    print("\nSUCESSO! Chaves ECC criadas na pasta.")
    print(f"Local: {os.getcwd()}")

if __name__ == "__main__":
    criar_chaves_ecc()
    input("\nPressione [ENTER] para sair...")