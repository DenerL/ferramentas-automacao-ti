import os
import sys
import zipfile
import shutil
from datetime import datetime, timedelta

def fazer_backup():
    # 1. Configuração de Origem e Destino
    pastas_origem = [
        os.path.join(os.path.expanduser('~'), 'Desktop'),
        os.path.join(os.path.expanduser('~'), 'Documents'),
        os.path.join(os.path.expanduser('~'), 'Downloads')
    ]
        
    pasta_destino = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))

    # --- REGRAS DE EXCLUSÃO (FILTROS) ---
    pastas_ignoradas = ['appdata', 'node_modules', 'cache', '.git', 'local settings', 'temp']
    extensoes_ignoradas = ['.mkv', '.avi', '.iso', '.exe', '.msi', '.tmp', '.lnk']
    
    # TAMANHO MÁXIMO EM BYTES (100 MB) para o backup não demorar uma eternidade
    TAMANHO_MAXIMO_ARQUIVO = 100 * 1024 * 1024 

    # 2. Nome do arquivo único com Data e Hora
    data_atual = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    nome_arquivo_zip = f"Backup_TI_{data_atual}.zip"
    caminho_zip_final = os.path.join(pasta_destino, nome_arquivo_zip)

    print(f"=== INICIANDO BACKUP SELETIVO OTIMIZADO ===")
    print(f"Salvando em: {caminho_zip_final}\n")
    
    total_arquivos_salvos = 0
    total_arquivos_ignorados = 0

    # 3. Criação do ZIP e Varredura com Filtros
    try:
        with zipfile.ZipFile(caminho_zip_final, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for pasta in pastas_origem:
                if os.path.exists(pasta):
                    print(f"Analisando pasta: {pasta}")
                    nome_pasta_raiz = os.path.basename(pasta)
                    
                    for raiz, dirs, ficheiros in os.walk(pasta):
                        # FILTRO DE PASTAS
                        dirs[:] = [d for d in dirs if d.lower() not in pastas_ignoradas]
                        
                        for ficheiro in ficheiros:
                            caminho_completo = os.path.join(raiz, ficheiro)
                            nome_ficheiro_lower = ficheiro.lower()
                            _, extensao = os.path.splitext(nome_ficheiro_lower)
                            
                            # FILTRO DE EXTENSÕES E TEMPORÁRIOS
                            if extensao in extensoes_ignoradas or nome_ficheiro_lower.startswith('~$'):
                                total_arquivos_ignorados += 1
                                continue 
                            
                            try:
                                if os.path.exists(caminho_completo):
                                    # FILTRO DE TAMANHO: Pula se o arquivo for maior que 100MB
                                    tamanho_arquivo = os.path.getsize(caminho_completo)
                                    if tamanho_arquivo > TAMANHO_MAXIMO_ARQUIVO:
                                        print(f"-> Ignorado por tamanho (>100MB): {ficheiro}")
                                        total_arquivos_ignorados += 1
                                        continue

                                    rel_path = os.path.relpath(caminho_completo, pasta)
                                    caminho_interno_zip = os.path.join(nome_pasta_raiz, rel_path)
                                    
                                    zipf.write(caminho_completo, caminho_interno_zip)
                                    total_arquivos_salvos += 1
                            except PermissionError:
                                total_arquivos_ignorados += 1
                                pass
                            except Exception as e:
                                print(f"Aviso: Não foi possível copiar {ficheiro}. Erro: {e}")

        # 4. Relatório Final e Auditoria
        tamanho_mb = os.path.getsize(caminho_zip_final) / (1024 * 1024)
        msg = (f"SUCESSO: Backup concluído! | Tamanho: {tamanho_mb:.2f} MB | "
               f"Arquivos salvos: {total_arquivos_salvos} | Ignorados/Filtros: {total_arquivos_ignorados}")
        print(f"\n{msg}")
        salvar_log(msg)
        
        # 5. Política de retenção (7 dias)
        limpar_backups_antigos(pasta_destino, dias_retencao=7)

    except Exception as e:
        msg_erro = f"ERRO CRÍTICO no backup: {e}"
        print(msg_erro)
        salvar_log(msg_erro)

def limpar_backups_antigos(pasta_backup, dias_retencao):
    print(f"\nVerificando política de retenção (Backups antigos)...")
    limite_tempo = datetime.now() - timedelta(days=dias_retencao)
    arquivos_removidos = 0
    
    for item in os.listdir(pasta_backup):
        caminho_item = os.path.join(pasta_backup, item)
        if os.path.isfile(caminho_item) and item.endswith('.zip'):
            data_modificacao = datetime.fromtimestamp(os.path.getctime(caminho_item))
            if data_modificacao < limite_tempo:
                try:
                    os.unlink(caminho_item)
                    print(f"-> Backup antigo removido: {item}")
                    arquivos_removidos += 1
                except Exception as e:
                    print(f"Erro ao remover arquivo antigo {item}: {e}")
                    
    if arquivos_removidos == 0:
        print("Nenhum backup antigo precisou de ser removido.")

def salvar_log(mensagem):
    data_hora = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    import sys
    pasta_base = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(pasta_base, 'log_backup.txt'), 'a', encoding='utf-8') as f:
        f.write(f"[{data_hora}] {mensagem}\n")

if __name__ == "__main__":
    fazer_backup()