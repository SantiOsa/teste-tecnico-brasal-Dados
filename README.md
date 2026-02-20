# Sistema de Controle de Tanque - Brasal Refrigerantes

Sistema de monitoramento em tempo real para controle de nível de tanque com bomba de saída e enchimento automático/manual.

### Opção 1: Instalação Automática
1. Execute `install.bat` (instala as dependências automaticamente)
2. Execute `start.bat` para iniciar o sistema

### Opção 2: Instalação Manual
1. Instale Python de: https://python.org
2. Abra o terminal/cmd na pasta do projeto
3. Execute: `pip install streamlit pandas plotly`
4. Execute: `streamlit run app.py`

## Estrutura do Projeto
- `app.py` - Aplicação principal
- `database.py` - Gerenciamento do banco de dados
- `start.bat` - Inicializador do sistema
- `install.bat` - Instalador de dependências
- `requirements.txt` - Lista de bibliotecas necessárias

## Acesso
Após iniciar, o sistema estará disponível em: http://localhost:8501

## Funcionalidades
- Controle de bomba de saída
- Enchimento automático e manual
- Visualização em tempo real do tanque
- Histórico e estatísticas
- Gráficos interativos
- Salvamento automático no banco SQLite

## Observações
- O banco de dados (tanque.db) é criado automaticamente
- Para parar o sistema, pressione Ctrl+C no terminal
- Os dados ficam salvos mesmo após fechar o sistema