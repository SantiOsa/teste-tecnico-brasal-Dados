# ============================================
# IMPORTAÇÕES DE BIBLIOTECAS
# ============================================
import streamlit as st        # Framework para criar interface web
import time                   # Biblioteca para controle de tempo
import database as db         # Módulo de acesso ao banco de dados
import pandas as pd           # Biblioteca para manipulação de dados tabulares
import plotly.express as px   # Biblioteca para criação de gráficos interativos

# ============================================
# CONFIGURAÇÃO DA PÁGINA
# ============================================
st.set_page_config(page_title="Sistema de Tanque - Brasal", layout="wide")

# Inicializa o banco de dados (cria tabelas se não existirem)
db.init_db()

# ============================================
# ESTILIZAÇÃO CSS E TÍTULO DA PÁGINA
# ============================================
st.markdown("""
    <style>
    /* Fundo do dashboard */
    .stApp {
        background-color: #f0f2f6;
    }
    
    /* Fundo das tabs e seções */
    .stTabs [data-baseweb="tab-panel"] {
        background-color: #f0f2f6;
    }
    
    .titulo-brasal {
        background: linear-gradient(90deg, #D32027 0%, #FF6B00 100%);
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 4px 8px rgba(211, 32, 39, 0.3);
    }
    .titulo-brasal h1 {
        color: white;
        margin: 0;
        font-weight: bold;
    }
    </style>
    <div class="titulo-brasal">
        <h1>Sistema de Controle de Tanque - Brasal Refrigerantes</h1>
    </div>
""", unsafe_allow_html=True)

# ============================================
# INICIALIZAÇÃO DO ESTADO DA SESSÃO
# ============================================

# Inicializa o nível do tanque em 50%
if "nivel" not in st.session_state:
    st.session_state.nivel = 50.0

# Inicializa o timestamp do último salvamento
if 'ultimo_salvamento' not in st.session_state:
    st.session_state.ultimo_salvamento = time.time()

# ============================================
# CRIAÇÃO DAS ABAS DO SISTEMA
# ============================================
tab1, tab2 = st.tabs(["Sistema", "Histórico e Estatísticas"])

# ============================================
# ABA 1: SISTEMA DE CONTROLE DO TANQUE
# ============================================
with tab1:
    st.subheader("Controles")

    # Divide a tela em 2 colunas para os controles
    col1, col2 = st.columns(2)

    # --- COLUNA 1: Controle da Bomba de Saída ---
    with col1:
        st.write("**Bomba de Saída**")
        # Toggle (interruptor) para ligar/desligar a bomba
        bomba_ligada = st.toggle("Bomba", value=False)
        
        # Se a bomba estiver ligada, mostra slider para controlar vazão
        if bomba_ligada:
            vazao_saida = st.slider("Vazão da Bomba (%)", 0, 100, 0)
        else:
            vazao_saida = 0

    # --- COLUNA 2: Controle de Enchimento ---
    with col2:
        st.write("**Enchimento do Tanque**")
        # Toggle para escolher entre modo automático ou manual
        modo_automatico = st.toggle("Modo Automático", value=True)
        
        if modo_automatico:
            # Modo automático: vazão fixa de 5%/s
            st.info("Enchimento automático: 5%/s")
            vazao_entrada = 5
        else:
            # Modo manual: usuário controla a vazão com slider
            vazao_entrada = st.slider("Vazão de Entrada (%)", 0, 100, 5, key="entrada")

    # ============================================
    # CÁLCULO DA FÍSICA DO TANQUE
    # ============================================
    # A bomba esvazia o tanque (subtrai)
    st.session_state.nivel -= vazao_saida * 0.1 
    # A entrada enche o tanque (adiciona)
    st.session_state.nivel += vazao_entrada * 0.1 

    # Limita o nível entre 0% e 100% (evita valores impossíveis)
    st.session_state.nivel = max(0, min(100, st.session_state.nivel))

    # Guarda o nível atual em variável local para facilitar uso
    nivel = st.session_state.nivel

    # ============================================
    # SISTEMA DE SALVAMENTO AUTOMÁTICO
    # ============================================
    # Verifica quanto tempo passou desde o último salvamento
    tempo_decorrido = time.time() - st.session_state.ultimo_salvamento
    # Se passaram 10 segundos ou mais, salva os dados no banco
    if tempo_decorrido >= 10:
        db.salvar_historico(nivel, vazao_entrada, vazao_saida, bomba_ligada)
        st.session_state.ultimo_salvamento = time.time()

    # ============================================
    # LAYOUT DE VISUALIZAÇÃO
    # ============================================
    # Divide em 2 colunas: a da esquerda para o tanque visual, e a da direita para as métricas
    col_tanque, col_metricas = st.columns([2, 1])

    # --- VISUALIZAÇÃO DO TANQUE ---
    with col_tanque:
        # Define a cor da água: azul se tem líquido, cinza se vazio
        cor_agua = "linear-gradient(to top, #3498db, #5dade2)" if nivel > 0 else "#ecf0f1"

        # Cria HTML/CSS do tanque visual animado
        html_tanque = f"""
        <style>
        .tanque-container {{
            text-align: center;
            margin: 40px auto;
            max-width: 300px;
        }}
        .tanque {{
            width: 250px;
            height: 450px;
            border: 6px solid #A11B1F;
            border-radius: 25px;
            margin: 0 auto;
            position: relative;
            background: #f5f5f5;
            overflow: hidden;
            box-shadow: 0 8px 16px rgba(211, 32, 39, 0.3);
        }}
        .agua {{
            position: absolute;
            bottom: 0;
            width: 100%;
            height: {nivel}%;
            background: {cor_agua};
            transition: height 0.3s ease;
        }}
        .nivel-texto {{
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            font-size: 48px;
            font-weight: bold;
            color: #2c2c2c;
            text-shadow: 2px 2px 4px rgba(255,255,255,0.9);
            z-index: 10;
        }}
        </style>

        <div class="tanque-container">
            <div class="tanque">
                <div class="agua"></div>
                <div class="nivel-texto">{int(nivel)}%</div>
            </div>
        </div>
        """

        # Renderiza o HTML do tanque na página
        st.markdown(html_tanque, unsafe_allow_html=True)

    # --- MÉTRICAS LATERAIS ---
    with col_metricas:
        # Adiciona margem superior para alinhar com o centro do tanque
        st.markdown("<div style='margin-top: 200px;'></div>", unsafe_allow_html=True)
        
        # Exibe a vazão de entrada atual
        st.metric("Vazão de Entrada", f"{vazao_entrada:.2f}%/s")
        
        # Espaçamento entre as métricas
        st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
        
        # Exibe a vazão de saída atual
        st.metric("Vazão de Saída", f"{vazao_saida:.2f}%/s")

    # ============================================
    # INFORMAÇÕES DE SALVAMENTO
    # ============================================
    st.divider()
    # Exibe caixa informativa com dados do sistema
    st.markdown(f"""
        <div style='background-color: #f8f8f8; padding: 10px; border-radius: 5px; border-left: 4px solid #D32027;'>
            <small>
                Dados salvos automaticamente a cada 10 segundos | 
                Total de registros: <strong>{db.obter_estatisticas()['total_registros']}</strong>
            </small>
        </div>
    """, unsafe_allow_html=True)

# ============================================
# ABA 2: HISTÓRICO E ESTATÍSTICAS
# ============================================
with tab2:
    # Busca estatísticas do banco de dados
    stats = db.obter_estatisticas()

    # ============================================
    # MÉTRICAS ESTATÍSTICAS
    # ============================================
    # Divide em 5 colunas para exibir as métricas
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total de Registros", f"{stats['total_registros']:,}")

    with col2:
        st.metric("Nível Médio", f"{stats['nivel_medio']:.1f}%")
    
    with col3:
        st.metric("Nível Máximo", f"{stats['nivel_maximo']:.1f}%")
    
    with col4:
        st.metric("Nível Mínimo", f"{stats['nivel_minimo']:.1f}%")

    with col5:
        st.metric("Total Bombeado Hoje", f"{stats['total_bombeado_hoje']:.2f}%")

    st.divider()

    # ============================================
    # BOTÃO PARA LIMPAR HISTÓRICO
    # ============================================
    if st.button("Limpar Todo o Histórico", type="secondary"):
        db.limpar_todo_historico()
        st.success("Histórico apagado com sucesso!")
        st.rerun()

    # ============================================
    # BUSCA E PROCESSAMENTO DOS DADOS
    # ============================================
    # Busca os últimos 100 registros do banco
    dados = db.buscar_historico(limite=100)

    if dados:
        # Converte os dados para DataFrame Pandas
        df = pd.DataFrame(dados, columns=['Data/Hora', 'Nível (%)', 'Entrada (%/s)', 'Saída (%/s)', 'Bomba'])
        
        # Converte a coluna de timestamp para formato datetime
        df['Data/Hora'] = pd.to_datetime(df['Data/Hora'])
        
        # ============================================
        # GRÁFICO 1: EVOLUÇÃO DO NÍVEL
        # ============================================
        st.subheader("Evolução do Nível do Tanque")
        # Cria gráfico de linha mostrando como o nível variou ao longo do tempo
        fig_nivel = px.line(df, x='Data/Hora', y='Nível (%)', 
                            title='Nível do Tanque ao Longo do Tempo',
                            labels={'Nível (%)': 'Nível (%)', 'Data/Hora': 'Data/Hora'})
        # Customiza a cor (vermelho Brasal) e espessura da linha
        fig_nivel.update_traces(line_color='#D32027', line_width=3)
        st.plotly_chart(fig_nivel, use_container_width=True)
        
        # ============================================
        # GRÁFICO 2: COMPARAÇÃO DE VAZÕES
        # ============================================
        st.subheader("Vazões de Entrada e Saída")
        # Cria gráfico com duas linhas: entrada (laranja) e saída (vermelho)
        fig_vazoes = px.line(df, x='Data/Hora', y=['Entrada (%/s)', 'Saída (%/s)'],
                             title='Comparação de Vazões',
                             labels={'value': 'Vazão (%/s)', 'variable': 'Tipo', 'Data/Hora': 'Data/Hora'},
                             color_discrete_map={'Entrada (%/s)': '#FF6B00', 'Saída (%/s)': '#D32027'})
        st.plotly_chart(fig_vazoes, use_container_width=True)
        
        # ============================================
        # GRÁFICO 3: STATUS DA BOMBA
        # ============================================
        st.subheader("Status da Bomba")
        # Converte boolean para numérico (0 ou 1) para plotar
        df['Status'] = df['Bomba'].astype(int)
        
        # Cria gráfico de linha em formato escada
        fig_bomba = px.line(df, x='Data/Hora', y='Status',
                           title='Histórico de Acionamento da Bomba',
                           labels={'Status': 'Status', 'Data/Hora': 'Data/Hora'})
        
        # Customiza: linha escada vermelha, eixo Y com textos ao invés de números
        fig_bomba.update_traces(line_color='#D32027', line_width=3, line_shape='hv')
        fig_bomba.update_yaxes(tickmode='array', tickvals=[0, 1], ticktext=['Desligada', 'Ligada'])
        fig_bomba.update_layout(yaxis_range=[-0.1, 1.1])
        
        st.plotly_chart(fig_bomba, use_container_width=True)
        
        # ============================================
        # TABELA DE DADOS
        # ============================================
        st.subheader("Tabela de Dados")
        # Remove coluna auxiliar 'Status' que foi criada apenas para o gráfico
        df_tabela = df.drop('Status', axis=1).copy()
        # Converte valores da bomba para texto legível
        df_tabela['Bomba'] = df_tabela['Bomba'].map({1: 'Ligada', 0: 'Desligada', True: 'Ligada', False: 'Desligada'})
        # Exibe a tabela com todos os dados
        st.dataframe(df_tabela, use_container_width=True, height=300)
           
    else:
        # Mensagem quando não há dados no banco
        st.info("Nenhum dado disponível ainda. Execute o sistema por alguns minutos para coletar dados.")

# ============================================
# SISTEMA DE AUTO-ATUALIZAÇÃO
# ============================================
# Pausa de 100ms antes de recarregar
time.sleep(0.1)
# Recarrega a página criando um loop infinito (animação contínua)
st.rerun()
