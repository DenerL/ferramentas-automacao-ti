import os
import sys
import time
import ctypes
import re
import subprocess
import traceback
import psutil

# Constantes de Cores ANSI
C_RESET = "0"
C_RED = "31"
C_GREEN = "32"
C_YELLOW = "33"
C_CYAN = "36"
C_BOLD_CYAN = "1;36"

sys.setrecursionlimit(5000)

GERAR_LOG = False

# --- SISTEMA DE EXPORTAÇÃO PARA EXCEL (CSV) ---
def obter_caminho_csv():
    if getattr(sys, 'frozen', False):
        pasta_do_exe = os.path.dirname(sys.executable)
    else:
        pasta_do_exe = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(pasta_do_exe, 'relatorio_excel.csv')

def inicializar_csv():
    """Cria o cabeçalho do arquivo CSV se ele não existir."""
    global GERAR_LOG
    if not GERAR_LOG:
        return

    caminho = obter_caminho_csv()
    if not os.path.exists(caminho):
        with open(caminho, 'w', encoding='utf-8-sig') as f:
            f.write("Data/Hora;Categoria;Metrica;Valor\n")

def salvar_excel(categoria, metrica, valor):
    """Salva os dados limpos em formato de colunas no arquivo CSV."""
    global GERAR_LOG
    if not GERAR_LOG:
        return

    caminho = obter_caminho_csv()
    data_hora = time.strftime('%d/%m/%Y %H:%M:%S')
    
    valor_limpo = str(valor).strip().replace('\n', ' | ').replace('\r', '').replace(';', ',')
    metrica_limpa = str(metrica).strip().replace(';', ',')
    
    linha_csv = f"{data_hora};{categoria};{metrica_limpa};{valor_limpo}\n"
    
    with open(caminho, 'a', encoding='utf-8-sig') as f:
        f.write(linha_csv)

# --- UTILITÁRIOS DE TELA (APENAS VISUAL) ---
def print_colored(text, color_code):
    return f"\033[{color_code}m{text}\033[0m"

def print_warning(text):
    print(print_colored(f"[!] {text}", C_YELLOW))

def progress_bar(percent, width=20):
    filled = int(width * percent / 100)
    bar = "█" * filled + "░" * (width - filled)
    color = C_GREEN if percent < 70 else C_YELLOW if percent < 90 else C_RED
    return print_colored(f"[{bar}] {percent}%", color)

def log_header(titulo):
    header = f" {titulo} "
    print(f"\n" + print_colored(f"{header:=^60}", C_BOLD_CYAN))

def run_ps(cmd):
    try:
        result = subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-Command", cmd], capture_output=True, text=True, errors='replace', timeout=15)
    except subprocess.TimeoutExpired:
        return "Erro: Tempo limite excedido"
    if result.returncode != 0:
        print_warning(f"Erro ao executar PowerShell: {cmd}\n{result.stderr.strip()}")
    return result.stdout.strip()


# --- FUNÇÕES DO DIAGNÓSTICO ---
def diagnosticar_processos():
    log_header("RANKING DE CONSUMO DE MEMÓRIA (RAM)")
    mem_total = psutil.virtual_memory().total / (1024**2) 
    processos = sorted(psutil.process_iter(['name', 'memory_percent', 'cpu_percent']), 
                       key=lambda x: x.info['memory_percent'], reverse=True)[:10]
    
    print(print_colored(f"{'Nome do Processo':<25} | {'Uso de RAM':<15} | {'CPU %':<8}", C_RESET))
    print(print_colored("-" * 55, C_RESET))
    for p in processos:
        mem_usada = (p.info['memory_percent'] / 100) * mem_total
        cpu = p.info['cpu_percent']
        nome = p.info['name'][:24]
        
        line = f"{nome:<25} | {mem_usada:>7.2f} MB     | {cpu:>6.1f}%"
        color = C_RED if mem_usada > 800 or cpu > 70 else C_RESET
        print(print_colored(line, color))
        
        salvar_excel("Processo Mais Pesado", nome, f"RAM: {mem_usada:.2f} MB / CPU: {cpu:.1f}%")

def verificar_usuarios_locais():
    log_header("USUÁRIOS E PERMISSÕES")
    cmd = """
    $group = Get-LocalGroup | Where-Object { $_.SID -eq "S-1-5-32-544" };
    if ($group) { Get-LocalGroupMember -Group $group.Name | Select-Object -ExpandProperty Name }
    """
    output = run_ps(cmd)
    print("Administradores Locais Encontrados:")
    if output:
        print(print_colored(output, C_CYAN))
        salvar_excel("Segurança", "Admins Locais", output)
    else:
        erro = "Não foi possível listar os membros."
        print_warning(erro)
        salvar_excel("Segurança", "Admins Locais", erro)

def status_seguranca():
    log_header("SEGURANÇA DO ENDPOINT")
    cmd = "Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntiVirusProduct | Select-Object displayName, productState"
    output = run_ps(cmd)
    
    if output:
        print("Antivírus Detectados:")
        print(print_colored(output, C_CYAN))
        salvar_excel("Segurança", "Antivírus", output)
    else:
        aviso = "Nenhum Antivírus detectado via WMI"
        print(print_colored(f"⚠️ {aviso}!", C_RED))
        salvar_excel("Segurança", "Antivírus", aviso)

def exibir_saude_discos():
    log_header("SAÚDE DOS DISPOSITIVOS DE ARMAZENAMENTO")
    disco = psutil.disk_usage('C:')
    uso_c = f"{disco.percent}% ({disco.free // (1024**3)} GB livres)"
    print(f"Armazenamento (C:): {progress_bar(disco.percent)} {uso_c}")
    salvar_excel("Armazenamento", "Uso do Disco C:", uso_c)

    disk_life_cmd = 'Get-PhysicalDisk | ForEach-Object { $r = $_ | Get-StorageReliabilityCounter; $life = if($r.Wear -ne $null){100-$r.Wear}else{"N/A"}; "$($_.FriendlyName);$($_.HealthStatus);$($_.OperationalStatus);$($_.MediaType);$($_.BusType);$life" }'
    disk_life_out = run_ps(disk_life_cmd)
    if disk_life_out:
        print("\nUnidades Físicas:")
        for line in disk_life_out.splitlines():
            parts = line.split(';')
            if len(parts) == 6:
                name, health, status, media, bus, life = parts
                vida = f"{life}%" if life != "N/A" else ("Saudável" if health == "OK" else "Verificar")
                cor = C_GREEN if health == "OK" else C_YELLOW if health == "Warning" else C_CYAN
                
                detalhes = f"Tipo: {media} | Status: {status} | Saúde: {health} | Vida: {vida}"
                print(f"  - {name}:")
                print(print_colored(f"    {detalhes}", cor))
                salvar_excel("Armazenamento Físico", name, detalhes)

def exibir_saude_energia():
    log_header("SAÚDE DA BATERIA E FONTE DE ALIMENTAÇÃO")
    bat_health = "N/A"
    try:
        cmd_bat = "Get-CimInstance Win32_Battery -ErrorAction SilentlyContinue | ForEach-Object { [math]::Round(($_.FullChargeCapacity / $_.DesignCapacity) * 100, 1) }"
        res_bat = subprocess.run(["powershell", "-Command", cmd_bat], capture_output=True, text=True, timeout=5)
        if res_bat.stdout.strip():
            match = re.search(r"(\d+[\.,]?\d*)", res_bat.stdout)
            if match:
                valor = float(match.group(1).replace(',', '.'))
                bat_health = min(valor, 100.0)
    except:
        pass

    if isinstance(bat_health, float):
        print(f"Saúde da Bateria:     {progress_bar(bat_health)}")
        salvar_excel("Energia", "Saúde da Bateria", f"{bat_health}%")
    else:
        print("Saúde da Bateria:     N/A (Desktop ou Sem Bateria)")
        salvar_excel("Energia", "Saúde da Bateria", "N/A Desktop")

    psu_status = "N/A"
    try:
        cmd_psu = "(Get-CimInstance Win32_PowerSupply -ErrorAction SilentlyContinue).Status"
        res_psu = subprocess.run(["powershell", "-Command", cmd_psu], capture_output=True, text=True, timeout=5)
        if res_psu.stdout.strip():
            psu_status = res_psu.stdout.strip().upper()
        else:
            cmd_status = "(Get-CimInstance Win32_Battery -ErrorAction SilentlyContinue).BatteryStatus"
            res_status = subprocess.run(["powershell", "-Command", cmd_status], capture_output=True, text=True, timeout=5)
            if "2" in res_status.stdout:
                psu_status = "CONECTADO"
            elif "1" in res_status.stdout:
                psu_status = "NA BATERIA"
    except:
        pass

    if psu_status != "N/A":
        cor = 32 if psu_status in ["OK", "CONECTADO"] else 33
        print(f"Status da Fonte:      " + print_colored(psu_status, cor))
        salvar_excel("Energia", "Status da Fonte", psu_status)
    else:
        print("Status da Fonte:      N/A (Sensor não disponível)")

def exibir_detalhes_ram():
    log_header("DETALHES DA MEMÓRIA RAM E SISTEMA LOCAL")
    ram_cmd = 'Get-WmiObject Win32_PhysicalMemory | ForEach-Object { $t = $_.MemoryType; if($t -eq 0){$t = $_.SMBIOSMemoryType}; $gen = switch($t){20{"DDR"};21{"DDR2"};24{"DDR3"};26{"DDR4"};34{"DDR5"};default{"Outra"}}; "{0} MHz | {1} | {2} GB" -f $_.Speed, $gen, ([math]::round($_.Capacity / 1GB, 2)) }'
    ram_out = run_ps(ram_cmd)
    
    print("\nDetalhes da Memória RAM:")
    if ram_out:
        print(print_colored(f"{'Velocidade':<10} | {'Geração':<10} | {'Capacidade'}", C_RESET))
        print(print_colored("-" * 35, C_RESET))
        print(ram_out)
        salvar_excel("Hardware", "Memória RAM", ram_out)
    else:
        total_ram = round(psutil.virtual_memory().total / (1024**3), 2)
        print_warning(f"Total detectado: {total_ram} GB")
        salvar_excel("Hardware", "Memória RAM Total", f"{total_ram} GB")

    uptime_cmd = '$u = (Get-Date) - (Get-CimInstance Win32_OperatingSystem).LastBootUpTime; "{0} dias, {1} horas e {2} min" -f $u.Days, $u.Hours, $u.Minutes'
    uptime_str = run_ps(uptime_cmd)
    print(f"\nUltimo boot do Sistema: " + print_colored(uptime_str, C_CYAN))
    salvar_excel("Sistema", "Uptime", uptime_str)
    
    ip_cmd = "Get-NetIPAddress -AddressFamily IPv4 -InterfaceAlias 'Ethernet*' | Where-Object {$_.IPAddress -ne '127.0.0.1'} | ForEach-Object { $_.IPAddress }"
    ip_address = run_ps(ip_cmd)
    if ip_address:
        print(f"\nEndereço IP Local: "+ print_colored(ip_address, C_CYAN))
        salvar_excel("Rede", "IP Local", ip_address)

def placa_video(): 
    log_header("INFORMAÇÕES DA PLACA DE VÍDEO")
    gpu_cmd = 'Get-WmiObject Win32_VideoController | ForEach-Object { "{0} | {1} MB | Driver: {2}" -f $_.Name, [math]::round($_.AdapterRAM / 1MB, 2), $_.DriverVersion }'
    gpu_out = run_ps(gpu_cmd)
    
    if gpu_out:
        print("\nPlaca de Vídeo Detectada:")
        print(gpu_out)
        salvar_excel("Hardware", "Placa de Vídeo", gpu_out)
    else:
        print_warning("Não foi possível obter informações da placa de vídeo.")

def exibir_temperaturas():
    log_header("TEMPERATURAS DOS COMPONENTES (WMI)")
    cmd = """
    try {
        $zones = Get-WmiObject -Namespace "root/wmi" -Class MSAcpi_ThermalZoneTemperature -ErrorAction Stop
        foreach ($z in $zones) {
            $tempC = ($z.CurrentTemperature / 10) - 273.15
            # Filtra valores absurdos (algumas placas retornam 0 ou 3000 quando não suportam)
            if ($tempC -gt 0 -and $tempC -lt 150) {
                Write-Output "$($z.InstanceName);$([math]::Round($tempC, 1))"
            }
        }
    } catch {
        Write-Output "ERRO_WMI"
    }
    """
    out = run_ps(cmd)
    
    if out == "ERRO_WMI" or not out:
        aviso = "A placa-mãe/BIOS bloqueou a leitura nativa de temperatura."
        print_warning(aviso)
        print_warning("No Windows, ler temperaturas via script geralmente exige APIs de terceiros.")
        salvar_excel("Sensores", "Temperatura", "Bloqueado pela BIOS")
        return

    print(print_colored(f"{'Sensor / Instância do Sistema':<40} | {'Temperatura'}", C_RESET))
    print(print_colored("-" * 60, C_RESET))
    
    for line in out.splitlines():
        if ';' in line:
            nome, temp = line.split(';', 1)
            temp_float = float(temp.replace(',', '.'))
        
            cor = C_GREEN if temp_float < 60 else C_YELLOW if temp_float < 80 else C_RED
            print(f"{nome[:40]:<40} | " + print_colored(f"{temp} °C", cor))
            
            salvar_excel("Sensores", f"Temp: {nome[:15]}...", f"{temp} °C")

def data_formatacao():
    log_header("DATA DE INSTALAÇÃO DO WINDOWS")
    cmd_ps = "([WMI]'').ConvertToDateTime((Get-WmiObject Win32_OperatingSystem).InstallDate)"
    install_date = run_ps(cmd_ps)
    print(f"Sistema operacional instalado em: " + print_colored(install_date, C_GREEN))
    salvar_excel("Sistema", "Data de Instalação do Windows", install_date)

def diagnostico_latencia_media():
    log_header("MÉDIA DE RESPOSTA DA REDE (LATÊNCIA)")
    destinos = ["8.8.8.8", "www.google.com"]
    
    for alvo in destinos:
        print(f"A medir latência média para {alvo}...")
        tempos = []
        for _ in range(4):
            res = subprocess.run(["ping", "-n", "1", alvo], capture_output=True, text=True, errors='replace')
            if res.returncode == 0:
                match = re.search(r"(?:tempo|time)\s*=\s*(\d+)\s*ms", res.stdout, re.IGNORECASE)
                if match:
                    tempos.append(int(match.group(1)))
            time.sleep(0.5) 

        if tempos:
            media = sum(tempos) / len(tempos)
            cor = C_GREEN if media < 50 else C_YELLOW if media < 150 else C_RED
            status = "Excelente" if media < 50 else "Instável" if media < 150 else "Lenta"
            resultado = f"{media:.1f} ms ({status})"
            print(f"  -> {alvo}: " + print_colored(resultado, cor))
            salvar_excel("Rede", f"Latência ({alvo})", resultado)
        else:
            print_warning(f"  -> {alvo}: Sem resposta (Falha na conexão)")
            salvar_excel("Rede", f"Latência ({alvo})", "Falha na conexão")

def listar_janelas_ativas():
    log_header("JANELAS ABERTAS NO MOMENTO")
    cmd = 'Get-Process | Where-Object {$_.MainWindowTitle} | ForEach-Object { "$($_.Id);$($_.ProcessName);$($_.Responding);$($_.MainWindowTitle)" }'
    janelas_out = run_ps(cmd)
    
    lines = janelas_out.splitlines()
    if lines:
        print(print_colored(f"{'PID':<8} | {'Status':<12} | {'Executável':<15} | {'Título da Janela'}", C_RESET))
        print(print_colored("-" * 85, C_RESET))
        for line in lines:
            parts = line.split(';', 3)
            if len(parts) == 4:
                pid, name, resp, title = parts
                status = "Ativo" if resp == "True" else "Não Responde" if resp == "False" else "Desconhecido"
                print(f"{pid:<8} | {status:<12} | {name:<15} | {title}")
                if status == "Não Responde":
                    salvar_excel("Processos Travados", name, title)
    else:
        print_warning("Nenhuma janela de aplicativo detectada no momento.")


# ==========================================
# INÍCIO DO SCRIPT
# ==========================================
if __name__ == "__main__":
    if os.name == 'nt':
        ctypes.windll.kernel32.SetConsoleMode(ctypes.windll.kernel32.GetStdHandle(-11), 7)

    try:
        print("\n" + print_colored("="*60, C_BOLD_CYAN))
        resposta = input(print_colored(" [?] Deseja exportar os resultados para uma planilha CSV? (S/N): ", C_YELLOW)).strip().upper()
        
        if resposta == 'S':
            GERAR_LOG = True
            inicializar_csv()
            print(print_colored(" [OK] Exportação para CSV ATIVADA. O arquivo será salvo na mesma pasta.", C_GREEN))
        else:
            GERAR_LOG = False
            print(print_colored(" [!] Exportação para CSV DESATIVADA. O diagnóstico rodará apenas na tela.", C_RED))
        
        print(print_colored("="*60, C_BOLD_CYAN) + "\n")
        time.sleep(1)
        
        print("EXECUTANDO DIAGNÓSTICO RÁPIDO...")
        
        diagnosticar_processos()
        verificar_usuarios_locais()
        placa_video()
        exibir_temperaturas()
        exibir_saude_discos()
        exibir_saude_energia()  
        exibir_detalhes_ram()
        data_formatacao()
        listar_janelas_ativas()
        diagnostico_latencia_media()
        status_seguranca()
        
        print("\n" + "="*30)
        salvar_excel("Diagnóstico", "Status Final", "Concluído com Sucesso")
        input(print_colored("\n[!] Diagnóstico finalizado. Pressione Enter para sair...", C_GREEN))
        
    except Exception as e:
        print(print_colored(f"\n[ERRO CRÍTICO]: {str(e)}", C_RED))
        traceback.print_exc()
        salvar_excel("Diagnóstico", "ERRO CRÍTICO", str(e))
        print("\n" + "="*30)
        input("Pressione Enter para fechar...")