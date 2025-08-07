import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import undetected_chromedriver as uc
from const import Const
import logging
import os

def setup_driver():
    """Chromeドライバーをセットアップして返す"""
    profile_path = os.path.abspath("profile")
    options = uc.ChromeOptions()
    options.add_argument(f"--user-data-dir={profile_path}")
    options.add_argument("--profile-directory=Profile 1")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-logging")
    driver = uc.Chrome(options=options)
    return driver

def wait_click(driver, attribute, value):
    return WebDriverWait(driver, 300).until(EC.element_to_be_clickable((attribute, value)))

def wait_display(driver, attribute, value):
    return WebDriverWait(driver, 300).until(
        EC.visibility_of_element_located((attribute, value))
    )

def wait_change_url(driver):
    WebDriverWait(driver, 300).until(EC.url_changes(driver.current_url))

def login(driver):
    driver.get("https://with.is/sms_session/new?action_type=sign_in")
    wait_click(driver, By.ID, "ui-sign-in-phone-number-input").send_keys(Const.TELEPHONE_NUMBER)
    time.sleep(3)
    wait_click(driver, By.CSS_SELECTOR, "button.firebaseui-id-submit").click()

    wait_change_url(driver)

    # code = input("認証コードを入力して Enter を押してください：")
    # wait_click(driver, By.ID, "ui-sign-in-phone-confirmation-code-input").send_keys(code)
    # time.sleep(3)
    # wait_click(driver, By.CSS_SELECTOR, "button.firebaseui-id-submit").click()
    # wait_change_url(driver)

def trace(driver):
    page = 0
    while True:
        page += 1
        logging.info(f"{page}ページ目の処理開始")
        driver.get(f"https://with.is/?page={page}&paging_order=2")
        wait_click(driver, By.CSS_SELECTOR, 'a.needsclick')
        # 1. <a class="... needsclick ..."> を全部取得
        a_elements = driver.find_elements(By.CSS_SELECTOR, 'a.needsclick')

        # 2. href属性を取り出して絶対URLに変換
        base_url = driver.current_url.split('/')[0] + '//' + driver.current_url.split('/')[2]
        hrefs = [a.get_attribute('href') if a.get_attribute('href').startswith('http') else base_url + a.get_attribute('href') for a in a_elements]

        # 3. 各URLを別タブで開く
        for href in hrefs:
            original_tab = driver.current_window_handle
            driver.execute_script(f"window.open('{href}', '_blank');")
            time.sleep(3)  # タブの開きすぎを防ぐために少し待つ
            driver.switch_to.window(driver.window_handles[-1])
            driver.close()
            driver.switch_to.window(original_tab)
        logging.info(f"{page}ページ目の処理完了")

def is_login(driver):
    driver.get(f"https://with.is/")
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div.global-nav_header_login.open-dialog[data-dialog-id="sign-in-dialog"]'))
        )
        return False
    except:
        return True
