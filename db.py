"""
Módulo de conexão e operações no banco de dados PostgreSQL.
Utiliza SQLAlchemy com driver psycopg oficial (ou pg8000 como fallback),
suportando caracteres especiais na senha e tratamento robusto de conexão.
"""

import os
from datetime import date
import pandas as pd
from sqlalchemy import create_engine, text, URL

def get_engine(user="postgres", password="", host="127.0.0.1", port=5432, dbname="controle_financeiro"):
    """Cria e retorna a engine do SQLAlchemy usando URL.create para suportar caracteres especiais."""
    try:
        url = URL.create(
            drivername="postgresql+psycopg",
            username=user,
            password=password,
            host=host,
            port=int(port),
            database=dbname
        )
        return create_engine(url)
    except Exception:
        # Fallback para pg8000 se psycopg falhar
        url = URL.create(
            drivername="postgresql+pg8000",
            username=user,
            password=password,
            host=host,
            port=int(port),
            database=dbname
        )
        return create_engine(url)

def test_connection(engine=None, user="postgres", password="", host="127.0.0.1", port=5432, dbname="controle_financeiro"):
    """
    Testa se a conexão com o banco está ativa.
    Aceita tanto um objeto engine já criado quanto parâmetros avulsos.
    Retorna: (conectado: bool, engine: Engine, mensagem: str)
    """
    if engine is None:
        engine = get_engine(user=user, password=password, host=host, port=port, dbname=dbname)

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1;"))
        return True, engine, "Conectado com sucesso!"
    except Exception as e:
        return False, None, str(e)

def get_resumo_mes(engine, mes_ano="2026-10"):
    """Retorna o resumo consolidado de receitas e despesas do mês."""
    query = text("""
        WITH total_receitas AS (
            SELECT COALESCE(SUM(valor), 0) AS total_receita
            FROM receitas
            WHERE TO_CHAR(data_recebimento, 'YYYY-MM') = :mes_ano
        ),
        total_despesas AS (
            SELECT 
                COALESCE(SUM(valor), 0) AS total_despesa,
                COALESCE(SUM(CASE WHEN status = 'Pago' THEN valor ELSE 0 END), 0) AS total_pago,
                COALESCE(SUM(CASE WHEN status = 'Pendente' THEN valor ELSE 0 END), 0) AS total_pendente
            FROM despesas
            WHERE TO_CHAR(data_vencimento, 'YYYY-MM') = :mes_ano
        ),
        limite AS (
            SELECT 
                COALESCE(limite_lazer, 0) AS limite_lazer,
                COALESCE(meta_guardar_investir, 0) AS meta_investir
            FROM limites_orcamento
            WHERE mes_ano = :mes_ano
        ),
        gasto_lazer AS (
            SELECT COALESCE(SUM(d.valor), 0) AS gasto_lazer
            FROM despesas d
            JOIN categorias c ON d.id_categoria = c.id_categoria
            WHERE c.tipo = 'Lazer/Estilo de Vida'
              AND TO_CHAR(d.data_vencimento, 'YYYY-MM') = :mes_ano
        )
        SELECT 
            r.total_receita,
            d.total_despesa,
            d.total_pago,
            d.total_pendente,
            (r.total_receita - d.total_despesa) AS saldo_liquido,
            COALESCE(l.limite_lazer, 0) AS limite_lazer,
            COALESCE(gl.gasto_lazer, 0) AS gasto_lazer,
            (COALESCE(l.limite_lazer, 0) - COALESCE(gl.gasto_lazer, 0)) AS saldo_lazer,
            COALESCE(l.meta_investir, 0) AS meta_investir
        FROM total_receitas r
        CROSS JOIN total_despesas d
        LEFT JOIN limite l ON TRUE
        CROSS JOIN gasto_lazer gl;
    """)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params={"mes_ano": mes_ano})
    return df.iloc[0] if not df.empty else None

def get_contas_pendentes(engine):
    """Retorna todas as contas pendentes ordenadas por vencimento."""
    query = text("""
        SELECT 
            d.id_despesa,
            d.descricao,
            d.valor,
            d.data_vencimento,
            (d.data_vencimento - CURRENT_DATE) AS dias_restantes,
            d.status,
            c.nome AS categoria,
            c.tipo AS tipo_categoria
        FROM despesas d
        JOIN categorias c ON d.id_categoria = c.id_categoria
        WHERE d.status = 'Pendente'
        ORDER BY d.data_vencimento ASC;
    """)
    with engine.connect() as conn:
        return pd.read_sql(query, conn)

def get_todas_despesas(engine, mes_ano="2026-10"):
    """Retorna todas as despesas do mês selecionado."""
    query = text("""
        SELECT 
            d.id_despesa,
            d.descricao,
            d.valor,
            d.data_vencimento,
            d.data_pagamento,
            d.status,
            c.nome AS categoria,
            c.tipo AS tipo_categoria
        FROM despesas d
        JOIN categorias c ON d.id_categoria = c.id_categoria
        WHERE TO_CHAR(d.data_vencimento, 'YYYY-MM') = :mes_ano
        ORDER BY d.data_vencimento ASC;
    """)
    with engine.connect() as conn:
        return pd.read_sql(query, conn, params={"mes_ano": mes_ano})

def marcar_como_pago(engine, id_despesa):
    """Marca uma despesa como paga e preenche a data atual."""
    query = text("""
        UPDATE despesas
        SET status = 'Pago', data_pagamento = CURRENT_DATE
        WHERE id_despesa = :id_despesa;
    """)
    with engine.begin() as conn:
        conn.execute(query, {"id_despesa": id_despesa})

def get_categorias(engine):
    """Retorna a lista de categorias para popular formulários."""
    query = text("SELECT id_categoria, nome, tipo FROM categorias ORDER BY tipo, nome;")
    with engine.connect() as conn:
        return pd.read_sql(query, conn)

def inserir_despesa(engine, descricao, valor, data_vencimento, id_categoria, recorrente=False, observacao=""):
    """Insere uma nova despesa no banco."""
    query = text("""
        INSERT INTO despesas (descricao, valor, data_vencimento, id_categoria, recorrente, observacao)
        VALUES (:descricao, :valor, :data_vencimento, :id_categoria, :recorrente, :observacao);
    """)
    with engine.begin() as conn:
        conn.execute(query, {
            "descricao": descricao,
            "valor": valor,
            "data_vencimento": data_vencimento,
            "id_categoria": id_categoria,
            "recorrente": recorrente,
            "observacao": observacao
        })

def inserir_receita(engine, descricao, valor, data_recebimento, origem, id_categoria):
    """Insere uma nova receita no banco."""
    query = text("""
        INSERT INTO receitas (descricao, valor, data_recebimento, origem, id_categoria)
        VALUES (:descricao, :valor, :data_recebimento, :origem, :id_categoria);
    """)
    with engine.begin() as conn:
        conn.execute(query, {
            "descricao": descricao,
            "valor": valor,
            "data_recebimento": data_recebimento,
            "origem": origem,
            "id_categoria": id_categoria
        })

def get_gastos_por_categoria(engine, mes_ano="2026-10"):
    """Retorna soma de despesas agrupada por categoria para gráficos."""
    query = text("""
        SELECT 
            c.nome AS categoria,
            c.tipo,
            SUM(d.valor) AS total
        FROM despesas d
        JOIN categorias c ON d.id_categoria = c.id_categoria
        WHERE TO_CHAR(d.data_vencimento, 'YYYY-MM') = :mes_ano
        GROUP BY c.nome, c.tipo
        ORDER BY total DESC;
    """)
    with engine.connect() as conn:
        return pd.read_sql(query, conn, params={"mes_ano": mes_ano})
