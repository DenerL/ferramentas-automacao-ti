import tkinter as tk
from tkinter import messagebox
import subprocess
import os
import sys

# --- FUNÇÕES DE CONTROLE ---

def abrir_ferramenta(comando):
    try:
        subprocess.Popen(comando, shell=True)
    except Exception as e:
        messagebox.showerror("Erro", f"Não foi possível abrir a ferramenta: {e}")

def rodar_script_proprio(nome_script, precisa_console=False):

    pasta_base = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
    caminho_script = os.path.join(pasta_base, nome_script)
    
    if not os.path.exists(caminho_script):
        messagebox.showwarning("Aviso", f"O arquivo '{nome_script}' não foi encontrado na pasta do painel.\n\nCaminho esperado:\n{caminho_script}")
        return

    try:
        if caminho_script.endswith(".py"):
            if precisa_console:
                comando = f'cmd.exe /k python "{caminho_script}"'
                subprocess.Popen(comando, creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                subprocess.Popen(f'python "{caminho_script}"', shell=True)
                
        else:
            if precisa_console:
                comando = f'cmd.exe /k "{caminho_script}"'
                subprocess.Popen(comando, creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                subprocess.Popen(f'"{caminho_script}"', shell=True)
                
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao rodar o script {nome_script}: {e}")

# --- AÇÕES DOS BOTÕES ---

def acao_limpeza():
    rodar_script_proprio("TempCleaner.exe", precisa_console=False)
    messagebox.showinfo("Sucesso", "A limpeza foi iniciada de forma invisível.\nO log será gerado na pasta do painel.")

def acao_diagnostico():
    rodar_script_proprio("Diagnostico_Hardware.exe", precisa_console=True)

def acao_backup():
    rodar_script_proprio("backup_automatico.exe", precisa_console=True)
    messagebox.showinfo("Sucesso", "O processo de backup foi iniciado.\nO arquivo Zip será gerado na pasta do painel.")

# --- CONFIGURAÇÃO DA JANELA VISUAL (TKINTER) ---
root = tk.Tk()
root.title("Central de Ferramentas TI - VieiraTech")
root.geometry("450x420")
root.configure(bg="#2c3e50") 

# Título do Painel
titulo = tk.Label(root, text="PAINEL DO TÉCNICO", font=("Arial", 16, "bold"), bg="#2c3e50", fg="#ecf0f1")
titulo.pack(pady=15)

# Subtítulo descritivo
subtitulo = tk.Label(root, text="Atalhos rápidos para manutenção de máquinas", font=("Arial", 10, "italic"), bg="#2c3e50", fg="#bdc3c7")
subtitulo.pack(pady=5)

# --- CONTAINER DE BOTÕES ---
frame_botoes = tk.Frame(root, bg="#2c3e50")
frame_botoes.pack(pady=15)

# Estilos dos botões
estilo_btn_win = {"font": ("Arial", 10, "bold"), "bg": "#34495e", "fg": "#ecf0f1", "width": 25, "height": 1, "bd": 2, "relief": "raised"}
estilo_btn_meu = {"font": ("Arial", 10, "bold"), "bg": "#27ae60", "fg": "#ecf0f1", "width": 25, "height": 1, "bd": 2, "relief": "raised"}

# --- BOTÕES DOS SEUS SCRIPTS ---
btn_limpeza = tk.Button(frame_botoes, text="⚡ Rodar Limpeza", **estilo_btn_meu, command=acao_limpeza)
btn_limpeza.grid(row=0, column=0, pady=8, padx=5)

btn_diagnostico = tk.Button(frame_botoes, text="🔍 Rodar Diagnóstico", **estilo_btn_meu, command=acao_diagnostico)
btn_diagnostico.grid(row=1, column=1, pady=8, padx=5)

btn_instalacao = tk.Button(frame_botoes, text="🔧 Rodar Instalação de Apps", **estilo_btn_meu, 
                           command=lambda: rodar_script_proprio("install.exe", precisa_console=False))
btn_instalacao.grid(row=0, column=1, pady=8, padx=5)

btn_backup = tk.Button(frame_botoes, text="📂 Criar Backup", **estilo_btn_meu, command=acao_backup)
btn_backup.grid(row=1, column=0, pady=8, padx=5)

# --- FERRAMENTAS NATIVAS DO WINDOWS ---
btn_gerenciador = tk.Button(frame_botoes, text="💻 Gerenciador de Dispositivos", **estilo_btn_win, command=lambda: abrir_ferramenta("devmgmt.msc"))
btn_gerenciador.grid(row=2, column=0, pady=8, padx=5)

btn_eventos = tk.Button(frame_botoes, text="📊 Visualizador de Eventos", **estilo_btn_win, command=lambda: abrir_ferramenta("eventvwr"))
btn_eventos.grid(row=2, column=1, pady=8, padx=5)

btn_disco = tk.Button(frame_botoes, text="💾 Gerenciador de Disco", **estilo_btn_win, command=lambda: abrir_ferramenta("diskmgmt.msc"))
btn_disco.grid(row=3, column=0, pady=8, padx=5)

btn_painel = tk.Button(frame_botoes, text="⚙️ Painel de Controle", **estilo_btn_win, command=lambda: abrir_ferramenta("control"))
btn_painel.grid(row=3, column=1, pady=8, padx=5)

btn_registro = tk.Button(frame_botoes, text="🔑 Editor do Registro (Regedit)", **estilo_btn_win, command=lambda: abrir_ferramenta("regedit"))
btn_registro.grid(row=4, column=0, pady=8, padx=5)

btn_teste_ping = tk.Button(frame_botoes, text="🌐 Teste de Conexão (Ping)", **estilo_btn_win, command=lambda: abrir_ferramenta(" start cmd /k ping www.google.com"))
btn_teste_ping.grid(row=4, column=1, pady=8, padx=5)

rodape = tk.Label(root, text="Desenvolvido por Dener Lucas | v1.0", font=("Arial", 8), bg="#2c3e50", fg="#7f8c8d")
rodape.pack(side="bottom", pady=10)

root.mainloop()