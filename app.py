"""
Sistema de Gestão Financeira Pessoal & Familiar
Interface desenvolvida com Streamlit e integrada ao PostgreSQL local.
"""

from datetime import date, datetime
import streamlit as st
import pandas as pd
import db
import alertas

# Configurações da página
st.set_page_config(
    page_title="Gestão Financeira Pessoal",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilização visual limpa e moderna
st.markdown("""
<style>
    .metric-card {
        background-color: #1e293b;
        border-radius: 10px;
        padding: 15px;
        color: white;
    }
    .stButton>button {
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# BARRA LATERAL (CONFIGURAÇÕES E FILTRO DE MÊS)
# -------------------------------------------------------------
st.sidebar.title("⚙️ Configurações")

# Estado de conexão no session_state
if "conectado" not in st.session_state:
    st.session_state["conectado"] = False
    st.session_state["engine"] = None
    st.session_state["msg_conn"] = ""

with st.sidebar.expander("🔌 Conexão PostgreSQL", expanded=not st.session_state["conectado"]):
    with st.form("form_conexao"):
        db_host = st.text_input("Host", value="127.0.0.1")
        db_port = st.number_input("Porta", value=5432)
        db_user = st.text_input("Usuário", value="postgres")
        db_pass = st.text_input("Senha", type="password", value="")
        db_name = st.text_input("Banco de Dados", value="controle_financeiro")
        btn_conectar = st.form_submit_button("🔌 Conectar ao Banco")

    if btn_conectar:
        engine_obj = db.get_engine(
            user=db_user, password=db_pass, host=db_host, port=db_port, dbname=db_name
        )
        conectado, _, msg = db.test_connection(engine=engine_obj)
        st.session_state["conectado"] = conectado
        st.session_state["engine"] = engine_obj
        st.session_state["msg_conn"] = msg
        if conectado:
            st.success("✅ Conectado com sucesso!")
            st.rerun()

if st.session_state["conectado"]:
    st.sidebar.success("✅ Conectado ao PostgreSQL!")
    if st.sidebar.button("Desconectar"):
        st.session_state["conectado"] = False
        st.session_state["engine"] = None
        st.rerun()
else:
    if st.session_state["msg_conn"]:
        st.sidebar.error("❌ Falha na conexão:")
        st.sidebar.caption(st.session_state["msg_conn"])
    st.warning("⚠️ **PostgreSQL Desconectado:** Por favor, digite sua senha na barra lateral à esquerda e clique em **'🔌 Conectar ao Banco'**.")
    st.stop()

engine = st.session_state["engine"]

# Filtro de Mês/Ano
mes_ano = st.sidebar.text_input("Mês de Referência (AAAA-MM)", value="2026-10")

st.sidebar.markdown("---")
st.sidebar.caption("💡 Dica: Mantenha este painel aberto para controlar gastos diários e checar vencimentos.")


# -------------------------------------------------------------
# CABEÇALHO & MÉTRICAS PRINCIPAIS
# -------------------------------------------------------------
st.title("💰 Gestão Financeira Familiar")
st.caption(f"Visão consolidada para o mês de **{mes_ano}**")

resumo = db.get_resumo_mes(engine, mes_ano=mes_ano)

if resumo is not None:
    c1, c2, c3, c4 = st.columns(4)

    # 1. Total Receitas
    c1.metric(
        label="🟢 Receitas do Mês",
        value=f"R$ {resumo['total_receita']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )

    # 2. Total Despesas
    c2.metric(
        label="🔴 Despesas Totais",
        value=f"R$ {resumo['total_despesa']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
        delta=f"R$ {resumo['total_pendente']:,.2f} a pagar",
        delta_color="inverse"
    )

    # 3. Saldo Líquido
    saldo = resumo['saldo_liquido']
    c3.metric(
        label="💵 Saldo Líquido",
        value=f"R$ {saldo:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
        delta="Positivo" if saldo >= 0 else "Negativo"
    )

    # 4. Limite de Lazer
    saldo_lazer = resumo['saldo_lazer']
    c4.metric(
        label="🏖️ Disponível para Lazer",
        value=f"R$ {saldo_lazer:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
        delta=f"Teto: R$ {resumo['limite_lazer']:,.2f}"
    )

    # Barra de Progresso do Lazer
    limite_lazer = resumo['limite_lazer']
    gasto_lazer = resumo['gasto_lazer']
    if limite_lazer > 0:
        pct = min(gasto_lazer / limite_lazer, 1.0)
        st.caption(f"Gastos em Lazer/Estilo de Vida: **R$ {gasto_lazer:,.2f}** de **R$ {limite_lazer:,.2f}** ({pct*100:.1f}% utilizado)")
        st.progress(pct)

st.markdown("---")

# -------------------------------------------------------------
# ABAS DE NAVEGAÇÃO
# -------------------------------------------------------------
tab_alertas, tab_despesas, tab_novo, tab_analise = st.tabs([
    "🚨 Alertas & Vencimentos",
    "📋 Todas as Despesas",
    "➕ Novo Lançamento",
    "📊 Raio-X & Onde Cortar"
])

# -------------------------------------------------------------
# TAB 1: ALERTAS E CONTAS A VENCER
# -------------------------------------------------------------
with tab_alertas:
    col_t1, col_t2 = st.columns([3, 1])
    with col_t1:
        st.subheader("🚨 Contas Pendentes e Próximos Vencimentos")
    with col_t2:
        if st.button("📲 Enviar Alerta no Telegram"):
            sucesso_tele, msg_tele = alertas.executar_alerta(engine=engine)
            if sucesso_tele:
                st.toast("✅ Alerta enviado para o seu Telegram!", icon="📲")
                st.success("Notificação enviada com sucesso para o seu celular!")
            else:
                st.error(msg_tele)

    pendentes = db.get_contas_pendentes(engine)

    if pendentes.empty:
        st.success("🎉 Nenhuma conta pendente! Todas as contas cadastradas já foram pagas.")
    else:
        for idx, row in pendentes.iterrows():
            dias = row['dias_restantes']
            col_info, col_btn = st.columns([4, 1])

            # Classificação por urgência
            if dias < 0:
                tag = f"🔴 **ATRASADA HÁ {abs(dias)} DIAS!**"
            elif dias == 0:
                tag = "🟡 **VENCE HOJE!**"
            elif dias <= 3:
                tag = f"🟠 Vence em {dias} dias"
            else:
                tag = f"🟢 Vence em {dias} dias"

            with col_info:
                st.markdown(f"**{row['descricao']}** — **R$ {row['valor']:,.2f}** ({row['categoria']})")
                st.caption(f"Vencimento: {row['data_vencimento'].strftime('%d/%m/%Y')} | {tag}")

            with col_btn:
                if st.button("✅ Marcar como Pago", key=f"btn_pago_{row['id_despesa']}"):
                    db.marcar_como_pago(engine, row['id_despesa'])
                    st.success(f"Conta '{row['descricao']}' marcada como Paga!")
                    st.rerun()
            st.divider()

# -------------------------------------------------------------
# TAB 2: TODAS AS DESPESAS DO MÊS
# -------------------------------------------------------------
with tab_despesas:
    st.subheader(f"📋 Despesas de {mes_ano}")
    todas = db.get_todas_despesas(engine, mes_ano=mes_ano)

    if todas.empty:
        st.info("Nenhuma despesa cadastrada para este mês.")
    else:
        # Formata datas para visualização limpa
        todas['Vencimento'] = pd.to_datetime(todas['data_vencimento']).dt.strftime('%d/%m/%Y')
        todas['Pagamento'] = pd.to_datetime(todas['data_pagamento']).dt.strftime('%d/%m/%Y').fillna('-')
        todas['Valor (R$)'] = todas['valor'].apply(lambda x: f"R$ {x:,.2f}")
        
        st.dataframe(
            todas[['descricao', 'Valor (R$)', 'categoria', 'tipo_categoria', 'Vencimento', 'Pagamento', 'status']],
            use_container_width=True,
            hide_index=True
        )

# -------------------------------------------------------------
# TAB 3: NOVO LANÇAMENTO RÁPIDO
# -------------------------------------------------------------
with tab_novo:
    st.subheader("➕ Adicionar Nova Despesa ou Receita")
    categorias_df = db.get_categorias(engine)

    tipo_registro = st.radio("O que você deseja cadastrar?", ["Despesa (Conta / Gasto)", "Receita (Entrada)"], horizontal=True)

    if tipo_registro.startswith("Despesa"):
        with st.form("form_despesa", clear_on_submit=True):
            f_desc = st.text_input("Descrição do Gasto (Ex: Conta de Luz, Mercado, iFood)")
            f_valor = st.number_input("Valor (R$)", min_value=0.01, step=10.0, format="%.2f")
            f_venc = st.date_input("Data de Vencimento", value=date.today())
            
            # Filtra categorias apenas de despesa
            cats_desp = categorias_df[categorias_df['tipo'] != 'Receita']
            cat_escolhida = st.selectbox("Categoria", options=cats_desp['nome'].tolist())
            
            f_recorrente = st.checkbox("Conta Fixa / Recorrente todo mês?")
            f_obs = st.text_input("Observação (Opcional)")

            btn_salvar = st.form_submit_button("💾 Salvar Despesa no Banco")
            if btn_salvar:
                if not f_desc:
                    st.error("Por favor, preencha a descrição.")
                else:
                    id_cat = int(cats_desp[cats_desp['nome'] == cat_escolhida]['id_categoria'].iloc[0])
                    db.inserir_despesa(engine, f_desc, f_valor, f_venc, id_cat, f_recorrente, f_obs)
                    st.success(f"Despesa '{f_desc}' cadastrada com sucesso no PostgreSQL!")
                    st.rerun()
    else:
        with st.form("form_receita", clear_on_submit=True):
            r_desc = st.text_input("Descrição da Entrada (Ex: Salário, Freelance)")
            r_valor = st.number_input("Valor Recebido (R$)", min_value=0.01, step=50.0, format="%.2f")
            r_data = st.date_input("Data do Recebimento", value=date.today())
            r_origem = st.text_input("Origem (Ex: CLT, Cliente X, Rendimento)")
            
            cats_rec = categorias_df[categorias_df['tipo'] == 'Receita']
            cat_rec_escolhida = st.selectbox("Categoria", options=cats_rec['nome'].tolist())

            btn_salvar_rec = st.form_submit_button("💾 Salvar Receita no Banco")
            if btn_salvar_rec:
                if not r_desc:
                    st.error("Por favor, preencha a descrição.")
                else:
                    id_cat_r = int(cats_rec[cats_rec['nome'] == cat_rec_escolhida]['id_categoria'].iloc[0])
                    db.inserir_receita(engine, r_desc, r_valor, r_data, r_origem, id_cat_r)
                    st.success(f"Receita '{r_desc}' cadastrada com sucesso no PostgreSQL!")
                    st.rerun()

# -------------------------------------------------------------
# TAB 4: RAIO-X & ONDE CORTAR GASTOS
# -------------------------------------------------------------
with tab_analise:
    st.subheader("✂️ Onde Posso Cortar Gastos Obsoletos?")
    st.caption("Identifique os ralos de dinheiro em categorias de lazer e supérfluos.")

    gastos_cat = db.get_gastos_por_categoria(engine, mes_ano=mes_ano)

    if gastos_cat.empty:
        st.info("Sem dados suficientes para gráficos.")
    else:
        col_graf1, col_graf2 = st.columns(2)

        with col_graf1:
            st.markdown("##### 📌 Gastos por Categoria (R$)")
            st.bar_chart(data=gastos_cat.set_index('categoria')['total'])

        with col_graf2:
            st.markdown("##### 🔍 Detalhes por Estilo de Vida (Cortes Potenciais)")
            lazer_df = gastos_cat[gastos_cat['tipo'] == 'Lazer/Estilo de Vida']
            if not lazer_df.empty:
                st.dataframe(
                    lazer_df[['categoria', 'total']],
                    use_container_width=True,
                    hide_index=True
                )
                total_lazer_cat = lazer_df['total'].sum()
                st.warning(f"💡 Você gastou **R$ {total_lazer_cat:,.2f}** em estilo de vida este mês. Aqui estão as oportunidades imediatas de corte e economia!")
            else:
                st.success("Nenhum gasto com lazer registrado neste mês!")
