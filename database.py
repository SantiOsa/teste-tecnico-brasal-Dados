# ============================================
# IMPORTAÇÕES DE BIBLIOTECAS
# ============================================
import sqlite3                # Biblioteca para trabalhar com banco de dados SQLite
from datetime import datetime  # Classe para trabalhar com datas e horários
import pytz                    # Biblioteca para trabalhar com timezones

# ============================================
# FUNÇÃO DE CONEXÃO COM O BANCO
# ============================================
def get_connection():
    """
    Cria e retorna uma conexão com o banco de dados SQLite.
    check_same_thread=False permite uso em múltiplas threads (necessário para Streamlit)
    """
    conn = sqlite3.connect('tanque.db', check_same_thread=False)
    return conn

# ============================================
# INICIALIZAÇÃO DO BANCO DE DADOS
# ============================================
def init_db():
    """
    Inicializa o banco de dados criando as tabelas necessárias se elas não existirem.
    Também insere configurações padrão.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Cria tabela para armazenar histórico de dados do tanque
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historico (
            id INTEGER PRIMARY KEY AUTOINCREMENT,    -- ID único crescente
            timestamp DATETIME,                      -- Data/hora no horário brasileiro
            nivel REAL,                              -- Nível do tanque (0-100%)
            vazao_entrada REAL,                      -- Vazão de entrada (%/s)
            vazao_saida REAL,                        -- Vazão de saída (%/s)
            bomba_ligada BOOLEAN                     -- Status da bomba (True/False)
        )
    ''')    
    
    # Salva alterações e fecha conexão
    conn.commit()
    conn.close()

# ============================================
# FUNÇÃO PARA SALVAR DADOS NO HISTÓRICO
# ============================================
def salvar_historico(nivel, vazao_entrada, vazao_saida, bomba_ligada):
    """
    Salva um registro no histórico com os dados atuais do sistema.
    
    Parâmetros:
    - nivel: Nível atual do tanque (0-100%)
    - vazao_entrada: Vazão de entrada atual (%/s)
    - vazao_saida: Vazão de saída atual (%/s)  
    - bomba_ligada: Status da bomba (True/False)
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Gera timestamp no horário de Brasília (UTC-3)
    tz_brasil = pytz.timezone('America/Sao_Paulo')
    timestamp_brasil = datetime.now(tz_brasil).strftime('%Y-%m-%d %H:%M:%S')
    
    # Insere novo registro com timestamp brasileiro
    cursor.execute('''
        INSERT INTO historico (timestamp, nivel, vazao_entrada, vazao_saida, bomba_ligada)
        VALUES (?, ?, ?, ?, ?)
    ''', (timestamp_brasil, nivel, vazao_entrada, vazao_saida, bomba_ligada))
    
    # Salva alterações e fecha conexão
    conn.commit()
    conn.close()

# ============================================
# FUNÇÃO PARA BUSCAR HISTÓRICO
# ============================================
def buscar_historico(limite=100):
    """
    Busca registros do histórico do banco de dados.
    
    Parâmetros:
    - limite: Quantidade máxima de registros a retornar (padrão: 100)
    
    Retorna:
    - Lista de tuplas com os dados (timestamp, nivel, vazao_entrada, vazao_saida, bomba_ligada)
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Busca registros ordenados do mais recente para o mais antigo
    cursor.execute('''
        SELECT timestamp, nivel, vazao_entrada, vazao_saida, bomba_ligada
        FROM historico
        ORDER BY timestamp DESC
        LIMIT ?
    ''', (limite,))
    
    # Obtém todos os resultados
    dados = cursor.fetchall()
    conn.close()
    
    return dados

# ============================================
# FUNÇÃO PARA LIMPAR TODO O HISTÓRICO
# ============================================
def limpar_todo_historico():
    """
    Remove TODOS os registros da tabela histórico.
    CUIDADO: Esta operação não pode ser desfeita!
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Deleta todos os registros da tabela historico
    cursor.execute('DELETE FROM historico')
    
    # Salva alterações e fecha conexão
    conn.commit()
    conn.close()

# ============================================
# FUNÇÃO PARA OBTER ESTATÍSTICAS
# ============================================
def obter_estatisticas():
    """
    Calcula e retorna estatísticas dos dados armazenados.
    
    Retorna:
    - Dicionário com estatísticas: total_registros, nivel_medio, nivel_maximo,
      nivel_minimo, total_bombeado_hoje
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Conta total de registros na tabela
    cursor.execute('SELECT COUNT(*) FROM historico')
    total_registros = cursor.fetchone()[0]
    
    # Calcula nível médio (média aritmética)
    cursor.execute('SELECT AVG(nivel) FROM historico')
    nivel_medio = cursor.fetchone()[0] or 0
    
    # Encontra nível máximo registrado
    cursor.execute('SELECT MAX(nivel) FROM historico')
    nivel_maximo = cursor.fetchone()[0] or 0
    
    # Encontra nível mínimo registrado
    cursor.execute('SELECT MIN(nivel) FROM historico')
    nivel_minimo = cursor.fetchone()[0] or 0
    
    # Soma total bombeado apenas no dia de hoje
    cursor.execute('''
        SELECT SUM(vazao_saida) FROM historico
        WHERE DATE(timestamp) = DATE('now')
    ''')
    total_bombeado_hoje = cursor.fetchone()[0] or 0
    
    conn.close()
    
    # Retorna todas as estatísticas em um dicionário
    return {
        'total_registros': total_registros,
        'nivel_medio': nivel_medio,
        'nivel_maximo': nivel_maximo,
        'nivel_minimo': nivel_minimo,
        'total_bombeado_hoje': total_bombeado_hoje
    }
