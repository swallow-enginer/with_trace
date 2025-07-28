import imaplib
import email
import re
import time
from const import Const
import logging

def get_code_url(email_address):
    # IMAPサーバー接続
    code_url_list = []
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(Const.GMAIL_ADDRESS, Const.GMAIL_APP_PASSWORD)
    mail.select("inbox")

    # 未読かつ送信元が plaza_info@irisplaza.co.jp のメールを検索
    result, data = mail.search(None, '(UNSEEN FROM "plaza_info@irisplaza.co.jp")')

    # 検索結果が空でないか確認
    if not data[0]:
        return code_url_list
    for num in data[0].split():
        code = None
        url = None
        result, msg_data = mail.fetch(num, '(RFC822)')
        raw_email = msg_data[0][1]
        msg = email.message_from_bytes(raw_email)

        # 送信先アドレスを取得
        if email_address != msg.get("To"):
            continue
        logging.info(f"email_address:{email_address}")

        # 本文を取得（プレーンテキスト優先）
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                if content_type == "text/plain" and "attachment" not in content_disposition:
                    charset = part.get_content_charset() or "utf-8"
                    body = part.get_payload(decode=True).decode(charset, errors="replace")
                    break
        else:
            charset = msg.get_content_charset() or "utf-8"
            body = msg.get_payload(decode=True).decode(charset, errors="replace")

        # 認証コードとURLを抽出
        code_match = re.search(r"認証コード\s*：\s*(\d{6})", body)
        url_match = re.search(r"https://www\.irisplaza\.co\.jp/[^\s]+", body)

        if code_match:
            code = code_match.group(1)

        if url_match:
            url = url_match.group(0)

        mail.store(num, '+FLAGS', '\\Seen')
        if code is None:
            logging.info("ERROR:認証コードが見つかりませんでした。")
            continue
        if url is None:
            logging.info("ERROR:URLが見つかりませんでした。")
            continue

        # web操作
        code_url_list.append({
            "code": code,
            "url": url,
            "email_address": email_address
        })
        logging.info(f"{email_address}の認証コード、URLを取得しました")
    mail.logout()
    return code_url_list