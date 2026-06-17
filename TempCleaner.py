import os 
import shutil 
import time
from datetime import datetime

def limpar_pastas():
    local_appdata = os.environ.get('LOCALAPPDATA', os.path.expanduser('~\\AppData\\Local'))
    system_root = os.environ.get('SYSTEMROOT', 'C:\\Windows')
    program_data = os.environ.get('PROGRAMDATA', 'C:\\ProgramData')

    pastas = [
        os.path.join(system_root, 'Prefetch'),
        os.path.join(local_appdata, r'Google\Chrome\User Data\Default\Cache'),
        os.path.join(local_appdata, 'Temp'),
        r'C:\Argus\Chromium-109.1.18\cache',
        os.path.join(system_root, 'Temp'),
        os.path.join(local_appdata, 'AnyDesk'),                             
        os.path.join(local_appdata, r'Microsoft\Office\16.0\WebServiceCache'),
        os.path.join(local_appdata, r'Packages\5319275A.WhatsAppDesktop_cv1g1gvanyjgm\LocalCache\Roaming\WhatsApp'),
        os.path.join(program_data, 'Milvus')
    ]
    
    total_itens_removidos = 0
    bytes_liberados = 0  

    for caminho in pastas:
        if os.path.exists(caminho):
            print(f"Iniciando limpeza na pasta: {caminho}")
            for item in os.listdir(caminho):
                caminho_item = os.path.join(caminho, item)
                try:

                    if os.path.isdir(caminho_item) and not os.path.islink(caminho_item):
                        tamanho_item = 0
                        for raiz, dirs, ficheiros in os.walk(caminho_item):
                            for f in ficheiros:
                                fp = os.path.join(raiz, f)
                                if os.path.exists(fp):
                                    tamanho_item += os.path.getsize(fp)
                    else:
                        tamanho_item = os.path.getsize(caminho_item) if os.path.exists(caminho_item) else 0

                    if os.path.isfile(caminho_item) or os.path.islink(caminho_item):
                        os.unlink(caminho_item)
                        total_itens_removidos += 1
                        bytes_liberados += tamanho_item  
                    elif os.path.isdir(caminho_item):
                        shutil.rmtree(caminho_item)
                        total_itens_removidos += 1
                        bytes_liberados += tamanho_item  
                        
                except PermissionError:
                    pass 
                except Exception as e:                    
                    print(f"Erro ao remover {caminho_item}: {e}")

    megas_liberados = bytes_liberados / (1024 * 1024)

    msg = f"Limpeza concluída: {total_itens_removidos} itens removidos. {megas_liberados:.2f} MB de espaço libertado."
    salvar_log(msg)
    print(msg)
    return total_itens_removidos
    
def salvar_log(mensagem):
    import sys
    if getattr(sys, 'frozen', False):
        pasta_do_exe = os.path.dirname(sys.executable)
    else:
        pasta_do_exe = os.path.dirname(os.path.abspath(__file__))
        
    caminho_do_log = os.path.join(pasta_do_exe, 'log_limpeza.txt')
    
    data_hora = datetime.now().strftime('%d/%m/%Y %H:%M:%S') 
    with open(caminho_do_log, 'a', encoding='utf-8') as f: 
        f.write(f"[{data_hora}] {mensagem}\n")
   
intervalo_horas = 5 * 60 * 60
print("Script de limpeza automática iniciado. A limpeza ocorrerá a cada 5 horas.")
ultima_execucao = 0

if __name__ == "__main__":
    print("Iniciando limpeza programada...")
    limpar_pastas()
    print("Processo concluído.")