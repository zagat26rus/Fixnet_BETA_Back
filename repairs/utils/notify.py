# repairs/utils/notify.py
import requests

def send_telegram_message(token: str, chat_id: str | int, text: str) -> None:
    if not token or not chat_id or not text:
        return
    try:
        requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": text},
            timeout=7
        )
    except Exception:
        # не роняем процесс из-за уведомлений
        pass
