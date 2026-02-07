# Aplicativo Desktop para envio de mensagens WhatsApp
# Estrutura inicial do projeto

import tkinter as tk
from tkinter import filedialog, messagebox


# Janela principal
class WhatsAppApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Envio de Mensagens WhatsApp")
        self.geometry("1000x600")

        # Botão para selecionar arquivo Excel
        self.excel_path = tk.StringVar()
        btn_select = tk.Button(
            self, text="Selecionar arquivo Excel", command=self.selecionar_arquivo
        )
        btn_select.pack(pady=10)
        self.lbl_arquivo = tk.Label(self, textvariable=self.excel_path)
        self.lbl_arquivo.pack(pady=5)

        # Botão para carregar contatos
        btn_carregar = tk.Button(
            self, text="Carregar contatos", command=self.carregar_contatos
        )
        btn_carregar.pack(pady=10)
        self.contatos = []

        # Área para exibir clientes sem website (tabela)
        from tkinter import ttk

        lbl_lista = tk.Label(self, text="Clientes sem website:")
        lbl_lista.pack(pady=(10, 0))
        self.tree_clientes = ttk.Treeview(
            self,
            columns=("Nome", "Telefone", "Endereço", "Ações"),
            show="headings",
            height=15,
        )
        self.tree_clientes.heading("Nome", text="Nome")
        self.tree_clientes.heading("Telefone", text="Telefone")
        self.tree_clientes.heading("Endereço", text="Endereço")
        self.tree_clientes.heading("Ações", text="Ações")
        self.tree_clientes.column("Nome", width=200)
        self.tree_clientes.column("Telefone", width=120)
        self.tree_clientes.column("Endereço", width=350)
        self.tree_clientes.column("Ações", width=80)
        self.tree_clientes.pack(pady=5, fill=tk.BOTH, expand=True)

        # Mensagem de status
        self.status_var = tk.StringVar()
        self.status_var.set("")
        self.lbl_status = tk.Label(self, textvariable=self.status_var, fg="blue")
        self.lbl_status.pack(pady=(0, 5))

        # Campo para personalizar mensagem
        lbl_msg = tk.Label(self, text="Mensagem personalizada:")
        lbl_msg.pack(pady=(10, 0))
        self.txt_msg = tk.Text(self, height=4, width=50)
        self.txt_msg.pack(pady=5)

        # Botão para enviar mensagens
        btn_enviar = tk.Button(
            self, text="Enviar mensagens via WhatsApp", command=self.enviar_mensagens
        )
        btn_enviar.pack(pady=20)

    def selecionar_arquivo(self):
        caminho = filedialog.askopenfilename(
            title="Selecione o arquivo Excel",
            filetypes=[("Arquivos Excel", "*.xlsx *.xls")],
        )
        if caminho:
            self.excel_path.set(caminho)

    def carregar_contatos(self):
        self.status_var.set("Carregando contatos...")
        import pandas as pd

        caminho = self.excel_path.get()
        if not caminho:
            messagebox.showwarning("Aviso", "Selecione um arquivo Excel primeiro!")
            return
        try:
            df = pd.read_excel(caminho)
            # Espera colunas: Name, Address, Phone, Website
            if not all(
                col in df.columns for col in ["Name", "Address", "Phone", "Website"]
            ):
                messagebox.showerror(
                    "Erro",
                    "O arquivo deve conter as colunas: Name, Address, Phone, Website",
                )
                return
            # Filtra apenas os que não têm website
            self.contatos = [
                c
                for c in df.to_dict("records")
                if not c["Website"]
                or str(c["Website"]).strip() == ""
                or str(c["Website"]).lower() == "nan"
            ]
            # Limpa tabela
            for item in self.tree_clientes.get_children():
                self.tree_clientes.delete(item)
            # Adiciona na tabela
            for idx, c in enumerate(self.contatos):
                acao = "Excluir"
                self.tree_clientes.insert(
                    "",
                    tk.END,
                    iid=str(idx),
                    values=(c["Name"], c["Phone"], c["Address"], acao),
                )
            self.tree_clientes.bind("<Button-1>", self.on_tree_click)
            self.status_var.set("")
            messagebox.showinfo(
                "Sucesso", f"{len(self.contatos)} clientes sem website carregados!"
            )
        except Exception as e:
            self.status_var.set("")
            messagebox.showerror("Erro", f"Erro ao ler o arquivo: {e}")

    def on_tree_click(self, event):
        # Detecta clique na coluna "Ações" para excluir
        region = self.tree_clientes.identify("region", event.x, event.y)
        if region == "cell":
            col = self.tree_clientes.identify_column(event.x)
            if col == "#4":  # Coluna "Ações"
                row = self.tree_clientes.identify_row(event.y)
                if row:
                    idx = int(row)
                    if self.tree_clientes.set(row, "Ações") == "Excluir":
                        self.tree_clientes.delete(row)
                        if idx < len(self.contatos):
                            del self.contatos[idx]
                        self.status_var.set("Contato removido da lista.")
                        self.after(2000, lambda: self.status_var.set(""))

    def enviar_mensagens(self):
        if not self.contatos:
            messagebox.showwarning("Aviso", "Carregue os contatos primeiro!")
            return
        mensagem = self.txt_msg.get("1.0", tk.END).strip()
        if not mensagem:
            messagebox.showwarning("Aviso", "Digite uma mensagem personalizada!")
            return
        self.status_var.set("Aguarde, iniciando envio de mensagens...")
        self.update_idletasks()
        try:
            from selenium import webdriver
            from selenium.webdriver.common.by import By
            from selenium.webdriver.common.keys import Keys
            from selenium.webdriver.chrome.service import Service
            import time
            import urllib.parse

            chromedriver_path = "chromedriver.exe"
            service = Service(chromedriver_path)
            options = webdriver.ChromeOptions()
            options.add_experimental_option("detach", True)
            driver = webdriver.Chrome(service=service, options=options)
            driver.get("https://web.whatsapp.com")
            messagebox.showinfo(
                "Atenção",
                "Escaneie o QR Code do WhatsApp Web e clique em OK para continuar.",
            )
            self.status_var.set("Aguardando login no WhatsApp Web...")
            self.update_idletasks()
            time.sleep(10)

            for i, contato in enumerate(self.contatos):
                telefone = str(contato["Phone"])
                msg = mensagem.format(**contato)
                url = f"https://web.whatsapp.com/send?phone={telefone}&text={urllib.parse.quote(msg)}"
                driver.get(url)
                self.status_var.set(
                    f"Enviando mensagem para {telefone} ({i+1}/{len(self.contatos)})..."
                )
                self.update_idletasks()
                time.sleep(12)  # tempo maior para garantir carregamento
                try:
                    caixa = None
                    # Tenta diferentes XPaths conhecidos
                    xpaths = [
                        "//div[@contenteditable='true'][@data-tab='10']",
                        "//div[@contenteditable='true'][@data-tab='6']",
                        "//div[@contenteditable='true']",
                        "//footer//div[@contenteditable='true']",
                    ]
                    for xp in xpaths:
                        try:
                            caixa = driver.find_element(By.XPATH, xp)
                            break
                        except Exception:
                            continue
                    if caixa:
                        caixa.send_keys(Keys.ENTER)
                        time.sleep(2)
                    else:
                        print(f"Campo de mensagem não encontrado para {telefone}!")
                        messagebox.showwarning(
                            "Aviso",
                            f"Não foi possível enviar para {telefone}: campo de mensagem não encontrado.",
                        )
                except Exception as e:
                    print(f"Erro ao enviar para {telefone}: {e}")
                    messagebox.showwarning(
                        "Aviso", f"Erro ao enviar para {telefone}: {e}"
                    )
            self.status_var.set("")
            messagebox.showinfo("Concluído", "Mensagens enviadas!")
        except Exception as e:
            self.status_var.set("")
            messagebox.showerror("Erro", f"Erro ao enviar mensagens: {e}")


if __name__ == "__main__":
    app = WhatsAppApp()
    app.mainloop()
