from web_operation import (
    setup_driver,
    login,
    trace,
    is_login,
)
import logging

def main():
    driver = setup_driver()
    try:
        if not is_login(driver):
            login(driver)
        trace(driver)
    except Exception as e:
        logging.error(f"エラー発生：{e}")
    finally:
        driver.quit()


if __name__ == "__main__":
    logging.basicConfig(filename='log/info.log', level=logging.INFO)
    main()