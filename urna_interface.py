import tkinter as tk
from tkinter import messagebox
import qrcode
from PIL import Image, ImageDraw, ImageFont, ImageTk # type: ignore
import os
import base64
import winsound

# Criptografia ECC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization

# --- Configurações ---
PASTA_IMPRESSAO = "impressora_simulada"
PASTA_ASSETS = "assets"

for p in [PASTA_IMPRESSAO, PASTA_ASSETS]:
    if not os.path.exists(p): os.makedirs(p)

class UrnaInterface:
    def __init__(self, master):
        self.master = master
        master.title("Justiça Eleitoral - VVPAT Seguro")
        master.geometry("1024x768")
        master.configure(bg="#f0f0f0")

        # Carregar Chave Privada
        try:
            with open("chave_privada.pem", "rb") as key_file:
                self.private_key = serialization.load_pem_private_key(key_file.read(), password=None)
        except:
            messagebox.showerror("Erro", "Chave privada não encontrada!")
            master.destroy()
            return

        # --- LAYOUT PRINCIPAL ---
        # Lado Esquerdo (Tela da Urna) e Lado Direito (Teclado)
        self.container = tk.Frame(master, bg="#d3d3d3", padx=20, pady=20)
        self.container.pack(expand=True, fill="both")

        # === TELA (Esquerda) ===
        self.frame_tela = tk.Frame(self.container, bg="white", width=600, height=500, relief="sunken", borderwidth=5)
        self.frame_tela.pack(side="left", fill="both", expand=True, padx=10)
        self.frame_tela.pack_propagate(False) # Impede que o frame encolha

        # Elementos da Tela
        self.lbl_topo = tk.Label(self.frame_tela, text="SEU VOTO PARA", bg="white", font=("Arial", 16), anchor="w")
        self.lbl_cargo = tk.Label(self.frame_tela, text="PRESIDENTE", bg="white", font=("Arial", 25, "bold"), anchor="center")
        
        self.lbl_numero_txt = tk.Label(self.frame_tela, text="Número:", bg="white", font=("Arial", 14), anchor="w")
        self.var_numero = tk.StringVar()
        self.entry_numero = tk.Entry(self.frame_tela, textvariable=self.var_numero, font=("Arial", 30), width=5, state="readonly", relief="flat")
        
        self.lbl_nome = tk.Label(self.frame_tela, text="", bg="white", font=("Arial", 18), anchor="w")
        self.lbl_partido = tk.Label(self.frame_tela, text="", bg="white", font=("Arial", 14), anchor="w")
        
        # Frame para Foto
        self.frame_foto = tk.Frame(self.frame_tela, bg="white", width=150, height=200)
        self.lbl_foto = tk.Label(self.frame_foto, bg="#cccccc", text="FOTO", relief="solid")
        
        # Rodapé da Tela
        self.lbl_instrucoes = tk.Label(self.frame_tela, text="APERTE:\nVERDE para CONFIRMAR\nLARANJA para CORRIGIR", 
                                       bg="white", font=("Arial", 10), justify="left", anchor="w")
        self.lbl_instrucoes.place(x=10, y=420)

        # === TECLADO (Direita) ===
        self.frame_teclado = tk.Frame(self.container, bg="#333333", width=350, padx=20, pady=20)
        self.frame_teclado.pack(side="right", fill="y", padx=10)

        # Botões Numéricos
        botoes = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0']
        r, c = 0, 0
        frame_nums = tk.Frame(self.frame_teclado, bg="#333333")
        frame_nums.pack(pady=20)
        
        for btn in botoes:
            tk.Button(frame_nums, text=btn, width=5, height=2, font=("Arial", 15, "bold"), bg="#111", fg="white",
                      activebackground="#555", relief="raised", command=lambda b=btn: self.digitar(b)).grid(row=r, column=c, padx=10, pady=10)
            c += 1
            if c > 2: c=0; r+=1
            if btn == '0': tk.Button(frame_nums, text=btn, width=5, height=2, font=("Arial", 15, "bold"), bg="#111", fg="white",
                                     command=lambda b=btn: self.digitar(b)).grid(row=3, column=1, padx=10, pady=10)

        # Botões de Ação (Branco, Laranja, Verde)
        frame_acoes = tk.Frame(self.frame_teclado, bg="#333333")
        frame_acoes.pack(pady=20)
        
        tk.Button(frame_acoes, text="BRANCO", bg="white", fg="black", width=8, height=2, font=("Arial", 10, "bold"), command=self.voto_branco).pack(side="left", padx=5)
        tk.Button(frame_acoes, text="CORRIGE", bg="orange", fg="black", width=8, height=2, font=("Arial", 10, "bold"), command=self.corrigir).pack(side="left", padx=5)
        tk.Button(frame_acoes, text="CONFIRMA", bg="green", fg="black", width=9, height=3, font=("Arial", 10, "bold"), command=self.confirmar).pack(side="left", padx=5)

        # Inicializar Estado
        self.reset_tela()

    def reset_tela(self):
        self.var_numero.set("")
        self.lbl_topo.place(x=10, y=10)
        self.lbl_cargo.place(x=10, y=50)
        self.lbl_numero_txt.place(x=10, y=120)
        self.entry_numero.place(x=100, y=115)
        
        self.lbl_nome.config(text="")
        self.lbl_partido.config(text="")
        self.lbl_nome.place_forget()
        self.lbl_partido.place_forget()
        self.frame_foto.place_forget()

    def digitar(self, digito):
        atual = self.var_numero.get()
        if len(atual) < 2:
            novo = atual + digito
            self.var_numero.set(novo)
            if len(novo) == 2:
                self.buscar_candidato(novo)

    def buscar_candidato(self, numero):
        # BANCO DE DADOS SIMULADO
        db = {
            "12": {"nome": "CIRO GOMES", "partido": "PDT"},
            "13": {"nome": "LUIZ INÁCIO LULA", "partido": "PT"},
            "22": {"nome": "JAIR BOLSONARO", "partido": "PL"}
        }
        
        candidato = db.get(numero)
        if candidato:
            self.lbl_nome.config(text="Nome: " + candidato["nome"])
            self.lbl_partido.config(text="Partido: " + candidato["partido"])
            self.lbl_nome.place(x=10, y=200)
            self.lbl_partido.place(x=10, y=240)
            
            # Tentar carregar foto
            try:
                caminho_foto = os.path.join(PASTA_ASSETS, f"{numero}.jpg")
                img = Image.open(caminho_foto)
                img = img.resize((150, 210)) # Tamanho 3x4
                self.foto_tk = ImageTk.PhotoImage(img)
                self.lbl_foto.config(image=self.foto_tk, text="")
            except:
                self.lbl_foto.config(image="", text="FOTO\nNÃO\nENCONTRADA")
            
            self.frame_foto.place(x=400, y=100)
            self.lbl_foto.pack(fill="both", expand=True)
        else:
            self.lbl_nome.config(text="VOTO NULO")
            self.lbl_nome.place(x=10, y=200)

    def voto_branco(self):
        self.reset_tela()
        self.lbl_nome.config(text="VOTO EM BRANCO")
        self.lbl_nome.place(x=150, y=200)
        self.var_numero.set("--")

    def corrigir(self):
        self.reset_tela()

    def confirmar(self):
        numero = self.var_numero.get()
        if not numero: return
        
        if numero == "--":
            nome = "BRANCO"
            numero_real = "00"
        else:
            db = {"12": "CIRO", "13": "LULA", "22": "BOLSONARO"}
            nome = db.get(numero, "NULO")
            numero_real = numero

        # Tocar som de confirmação
        try:
            winsound.Beep(1800, 400) # O som agudo característico
        except: pass

        self.gerar_voto_ecc(numero_real, nome)
        
        # Tela de FIM
        self.lbl_topo.place_forget()
        self.lbl_cargo.place_forget()
        self.lbl_numero_txt.place_forget()
        self.entry_numero.place_forget()
        self.lbl_nome.place_forget()
        self.lbl_partido.place_forget()
        self.frame_foto.place_forget()
        
        lbl_fim = tk.Label(self.frame_tela, text="FIM", font=("Arial", 60, "bold"), bg="white")
        lbl_fim.place(relx=0.5, rely=0.5, anchor="center")
        self.master.update()
        
        # Resetar após 3 segundos
        self.master.after(3000, lambda: [lbl_fim.destroy(), self.reset_tela()])

    def gerar_voto_ecc(self, numero, nome):
        # Lógica de criptografia mantida (igual ao anterior)
        dados = f"V:{numero}|N:{nome}"
        assinatura = self.private_key.sign(dados.encode('utf-8'), ec.ECDSA(hashes.SHA256()))
        ass_b64 = base64.b64encode(assinatura).decode('utf-8')
        payload = f"{dados}|ASS:{ass_b64}"
        
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=12, border=2)
        qr.add_data(payload)
        qr.make(fit=True)
        img_qr = qr.make_image(fill_color="black", back_color="white").convert('RGB')
        
        papel = Image.new('RGB', (500, 750), 'white')
        pos_x = (500 - img_qr.size[0]) // 2
        papel.paste(img_qr, (pos_x, 50))
        
        draw = ImageDraw.Draw(papel)
        y_text = img_qr.size[1] + 80
        draw.text((30, y_text), "JUSTIÇA ELEITORAL - VVPAT", fill="black", font=ImageFont.load_default())
        draw.text((30, y_text+30), f"Voto Confirmado: {nome}", fill="black", font=ImageFont.load_default())
        draw.text((30, y_text+60), f"Assinatura Digital (ECC):", fill="gray", font=ImageFont.load_default())
        draw.text((30, y_text+80), f"{ass_b64[:30]}...", fill="gray", font=ImageFont.load_default())

        path = os.path.join(PASTA_IMPRESSAO, f"voto_{numero}_{os.urandom(4).hex()}.png")
        papel.save(path)
        try: papel.show()
        except: pass

if __name__ == "__main__":
    root = tk.Tk()
    UrnaInterface(root)
    root.mainloop()