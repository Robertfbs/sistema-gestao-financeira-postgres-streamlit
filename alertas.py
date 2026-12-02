"""
Bot de Notificações Financeiras via Telegram Bot API.
Consulta contas pendentes no PostgreSQL e dispara alertas de vencimento.
Todas as credenciais são carregadas exclusivamente via variáveis de ambiente (.env).
"""

import json
import os
import urllib.request
import db


def carregar_env() -> dict:
    """Carrega variáveis do arquivo .env local e do ambiente do sistema operacional."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    config = {
        "TELEGRAM_BOT_TOKEN": os.getenv("TELEGRAM_BOT_TOKEN", ""),
        "TELEGRAM_CHAT_ID": os.getenv("TELEGRAM_CHAT_ID", ""),
        "DB_USER": os.getenv("DB_USER", "postgres"),
        "DB_HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "DB_PORT": os.getenv("DB_PORT", "5432"),
        "DB_NAME": os.getenv("DB_NAME", "controle_financeiro"),
        "DB_PASSWORD": os.getenv("DB_PASSWORD", ""),
    }
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    config[key.strip()] = val.strip().strip('"').strip("'")
    return config


def enviar_mensagem_telegram(texto: str, token: str = None, chat_id: str = None):
    """Envia uma mensagem formatada em HTML utilizando a Telegram Bot API."""
    config = carregar_env()
    token = token or config.get("TELEGRAM_BOT_TOKEN")
    chat_id = chat_id or config.get("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        return False, "TELEGRAM_BOT_TOKEN ou TELEGRAM_CHAT_ID não configurados no arquivo .env."

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps(
        {
            "chat_id": chat_id,
            "text": texto,
            "parse_mode": "HTML",
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10):
            return True, "Mensagem enviada com sucesso!"
    except Exception as e:
        return False, f"Erro ao enviar notificação no Telegram: {e}"


def gerar_relatorio_alertas(engine) -> str:
    """Consulta o PostgreSQL e gera a mensagem estruturada de alertas de vencimento."""
    pendentes = db.get_contas_pendentes(engine)

    if pendentes.empty:
        return "🎉 <b>Tudo em dia!</b> Nenhuma conta pendente registrada no momento."

    contas_atencao = pendentes[pendentes["dias_restantes"] <= 4]

    if contas_atencao.empty:
        msg = "✅ <b>Contas em dia!</b>\n\nNenhuma conta vence nos próximos 4 dias.\n"
        msg += f"Total de pendências futuras cadastradas: {len(pendentes)} conta(s)."
        return msg

    msg = "🚨 <b>ALERTA DE VENCIMENTO DE CONTAS</b> 🚨\n\n"
    msg += f"Você possui <b>{len(contas_atencao)} conta(s)</b> exigindo atenção imediata:\n\n"

    total_urgente = 0.0

    for _, row in contas_atencao.iterrows():
        dias = int(row["dias_restantes"])
        valor = float(row["valor"])
        total_urgente += valor
        venc_str = row["data_vencimento"].strftime("%d/%m/%Y")

        if dias < 0:
            status_tag = f"🔴 <b>ATRASADA HÁ {abs(dias)} DIAS!</b>"
        elif dias == 0:
            status_tag = "🟡 <b>VENCE HOJE!</b>"
        elif dias == 1:
            status_tag = "🟠 <b>Vence amanhã!</b>"
        else:
            status_tag = f"⏳ Vence em {dias} dias"

        msg += f"• <b>{row['descricao']}</b>\n"
        msg += f"  💰 R$ {valor:,.2f} | Vencimento: {venc_str}\n"
        msg += f"  Status: {status_tag}\n\n"

    msg += "━━━━━━━━━━━━━━━━━━━━\n"
    msg += f"💵 <b>Total a pagar com urgência:</b> R$ {total_urgente:,.2f}\n\n"
    msg += "💡 <i>Acesse o dashboard local para registrar a baixa após o pagamento.</i>"

    return msg


def executar_alerta(engine=None, senha_db: str = None):
    """Executa a checagem de contas pendentes no banco e dispara o alerta via Telegram."""
    config = carregar_env()
    senha = senha_db or config.get("DB_PASSWORD", "")

    if engine is None:
        engine = db.get_engine(
            user=config["DB_USER"],
            password=senha,
            host=config["DB_HOST"],
            port=int(config["DB_PORT"]),
            dbname=config["DB_NAME"],
        )

    conectado, _, err = db.test_connection(engine=engine)
    if not conectado:
        return False, f"Não foi possível conectar ao banco para buscar alertas: {err}"

    texto_alerta = gerar_relatorio_alertas(engine)
    return enviar_mensagem_telegram(texto_alerta)


if __name__ == "__main__":
    print("Iniciando verificação de contas pendentes...")
    sucesso, retorno = executar_alerta()
    print("Resultado:", retorno)
