# IT Support Automation Toolkit 🛠️ 🎛️

Uma central de ferramentas e automações desenvolvida em Python para otimizar a rotina de equipes de suporte de TI e infraestrutura. O projeto centraliza scripts modulares de manutenção preventiva, diagnóstico de hardware e rotinas de backup em um único painel interativo via linha de comando, eliminando tarefas repetitivas e aumentando a produtividade técnica.

---

## 📂 Estrutura do Ecossistema

O projeto foi desenhado de forma modular, onde cada script resolve uma dor real do dia a dia de infraestrutura:

* **`painel.py` (Centralizador):** O coração do projeto. Uma interface interativa via terminal que permite ao técnico escolher e executar qualquer uma das ferramentas disponíveis sem precisar rodar comandos separados.
* **`TempCleaner.py` (Otimização):** Varre e esvazia de forma segura diretórios de cache e arquivos temporários do sistema (`Temp`, `%TEMP%`, `Prefetch`), ignorando arquivos em uso e liberando espaço em disco silenciosamente.
* **`Saude_hardware.py` (Diagnóstico):** Coleta e analisa métricas essenciais dos componentes físicos da máquina (como uso de CPU, integridade de armazenamento e memória), gerando um relatório rápido sobre o estado do host.
* **`backup_automatico.py` (Segurança):** Automação responsável por compactar e direcionar arquivos críticos locais para diretórios de backup seguro, garantindo a integridade dos dados com logs de execução.

---

## 📋 Funcionalidades Chave

* **Interface Unificada:** Menu numérico intuitivo para execução rápida de tarefas.
* **Manutenção Preventiva Ágil:** Reduz o tempo de atendimento de chamados de lentidão de minutos para segundos.
* **Tratamento de Exceções Avançado:** Scripts preparados para lidar com arquivos bloqueados pelo sistema operacional sem interromper o fluxo.
* **Abstração de Complexidade:** Permite que técnicos de nível N1 executem procedimentos complexos com apenas um clique.

---

## 🛠️ Tecnologias Utilizadas

* **Python 3.x**
* **Bibliotecas Nativas (`os`, `sys`, `shutil`, `ctypes`):** Manipulação avançada de arquivos do sistema operacional Windows, caminhos dinâmicos e validação de permissões administrativas.
* *(Insira aqui se usou alguma biblioteca externa como `psutil` para o hardware ou `colorama` para o painel)*

---

## 🚀 Como Executar

> ⚠️ **Nota:** Devido à manipulação de pastas restritas do sistema (como o Prefetch do Windows), o terminal deve ser executado com privilégios de **Administrador**.

1. Clone o repositório:
```bash
   git clone [https://github.com/DenerL/ferramentas-automacao-ti.git](https://github.com/DenerL/ferramentas-automacao-ti.git)
