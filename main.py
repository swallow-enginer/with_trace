from mail import get_code_url
from web_operation import (
    input_email_and_submit,
    setup_driver,
    process_authentication,
    fill_and_submit_form,
    login,
    pokemon_entry,
)
import time
from const import Const
import logging

def main():
    logging.basicConfig(filename='info.log', level=logging.INFO)
    index = Const.ALIAS_START_INDEX
    original_email_address = Const.GMAIL_ADDRESS
    local_part, domain_part = original_email_address.split("@")
    while(True):
        logging.info("-" * 50)
        email_address = f"{local_part}+{Const.ALIAS_PREFIX}{str(index).zfill(5)}@{domain_part}"
        logging.info(f"{email_address}の登録を行います")
        code_url_list = send_email_address(email_address)
        for code_url_dict in code_url_list:
            code = code_url_dict.get("code", None)
            url = code_url_dict.get("url", None)
            email_address = code_url_dict.get("email_address", None)
            if code is None or url is None or email_address is None:
                logging.info("ERROR:code, url, email_addressのいずれかがない")
                continue
            driver = setup_driver()
            try:
                process_authentication(driver, code, url, email_address)
                fill_and_submit_form(driver, email_address)
                pokemon_entry(driver, email_address)
                logging.info(f"{email_address}の応募が完了しました。")
            except Exception as e:
                logging.info(f"ERROR:{e}")
            finally:
                driver.quit()

        index += 1

def send_email_address(email_address):
    input_email_and_submit(email_address)
    for attempt in range(1, 7):
        code_url_list = get_code_url(email_address)
        if code_url_list:
            return code_url_list
        time.sleep(10)
    logging.info("WARNING:6回試してもコードURLが取得できませんでした。")
    return []

if __name__ == "__main__":
    main()