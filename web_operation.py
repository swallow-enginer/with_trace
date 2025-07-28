import sys
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import undetected_chromedriver as uc
from const import Const
import logging

def setup_driver():
    """Chromeドライバーをセットアップして返す"""
    options = uc.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = uc.Chrome(options=options)
    return driver

def input_email_and_submit(email):
    """指定のURLにアクセスしてメールを入力し送信"""
    driver = setup_driver()
    try:
        driver.get("https://www.irisplaza.co.jp/index.php?KB=MAIL_CHECK&F=F7493CF2A5A536568F")
        email_input = driver.find_element(By.ID, "mail")
        email_input.send_keys(email)
        submit_button = WebDriverWait(driver, 30).until(EC.element_to_be_clickable((By.XPATH, '//input[@value="送信"]')))
        submit_button.click()
        logging.info(f"メールアドレスを送信しました:{email}")

        WebDriverWait(driver, 30).until(EC.text_to_be_present_in_element((By.TAG_NAME, "h2"), "新規会員登録受付完了"))
    except Exception as e:
        logging.info(f"新規会員登録画面でエラー:{e}")
    finally:
        driver.quit()

def process_authentication(driver, code, url, email_address):
    """認証コード入力"""
    logging.info(f"{email_address}の新規登録を行います")
    # 1. 指定URLに遷移
    driver.get(url)

    # 2. 認証コード入力（id="checkkey"）
    input_elem = driver.find_element(By.ID, "E_MAIL_KEY")
    input_elem.send_keys(code)

    # 3. 新規会員登録ボタンクリック（id="member_register_btn"）
    register_btn = WebDriverWait(driver, 30).until(EC.element_to_be_clickable((By.XPATH, '//input[@value="新規会員登録画面へ"]')))
    register_btn.click()

    # 4. 画面が移るまで待機
    # 確認画面まで待機
    WebDriverWait(driver, 30).until(
        lambda d: "https://www.irisplaza.co.jp/index.php?KB=KAIIN_SINKI" == d.current_url
    )

def fill_and_submit_form(driver, email_address):
    """新規登録入力"""
    logging.info(f"{email_address}の新規登録入力画面に遷移しました")
    # お名前・フリガナ
    driver.find_element(By.ID, "ISC_NAMAE").send_keys(Const.USER_NAME)
    driver.find_element(By.ID, "ISC_KANA").send_keys(Const.USER_KANA)

    # パスワード・確認用
    driver.find_element(By.ID, "ISC_PASS").send_keys(Const.USER_PASSWORD)
    driver.find_element(By.ID, "ISC_PASS_ONE").send_keys(Const.USER_PASSWORD)

    # 性別（男）
    driver.find_element(By.ID, "ISC_SEX2").click()

    # 誕生日
    driver.find_element(By.ID, "ISC_BIRTH_Y").send_keys(Const.USER_BIRTH_Y)
    driver.find_element(By.ID, "ISC_BIRTH_M").send_keys(Const.USER_BIRTH_M)
    driver.find_element(By.ID, "ISC_BIRTH_D").send_keys(Const.USER_BIRTH_D)

    # 郵便番号・電話番号
    driver.find_element(By.ID, "YUBIN").send_keys(Const.USER_ADDRESS)
    select_element = Select(driver.find_element(By.ID, "ISC_SEL_TDFK"))
    select_element.select_by_visible_text(Const.USER_PREFECTURES)
    driver.find_element(By.ID, "ISC_SICHOSON").send_keys(Const.USER_CITY)
    driver.find_element(By.ID, "ISC_BANCHI").send_keys(Const.USER_APARTMENT)
    driver.find_element(By.ID, "ISC_TEL").send_keys(Const.USER_TEL)

    # 規約同意
    checkbox = driver.find_element(By.ID, "agree")
    if not checkbox.is_selected():
        checkbox.click()

    checkbox = driver.find_element(By.ID, "gm1")
    if checkbox.is_selected():
        checkbox.click()

    # 「確認画面へ」ボタンをクリック
    driver.find_element(By.CSS_SELECTOR, 'input[type="submit"][value="確認画面へ"]').click()

    # 確認画面まで待機
    WebDriverWait(driver, 30).until(
        lambda d: "https://www.irisplaza.co.jp/index.php?KB=KAIIN_SINKI_DSP" == d.current_url
    )

    logging.info(f"{email_address}の新規登録確認画面に遷移しました")

    # 確認画面で登録
    WebDriverWait(driver, 30).until(EC.element_to_be_clickable((By.LINK_TEXT, "以上の内容で登録する"))).click()
    # 結果画面まで待機
    WebDriverWait(driver, 30).until(
        lambda d: "https://www.irisplaza.co.jp/index.php?KB=KAIIN_SINKI_FIN" == d.current_url
    )

    logging.info(f"{email_address}の新規登録完了画面に遷移しました")

def login(driver, email_address):
    """ログイン"""
    driver.get("https://www.irisplaza.co.jp/index.php?KB=MYPAGE")
    driver.find_element(By.NAME, "E_MAIL").send_keys(email_address)
    driver.find_element(By.NAME, "PASS").send_keys(Const.USER_PASSWORD)
    checkbox = driver.find_element(By.NAME, "ISC_MG_12")
    if not checkbox.is_selected():
        checkbox.click()
    WebDriverWait(driver, 30).until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="submit"][value="ログイン"]'))).click()
    WebDriverWait(driver, 30).until(
        EC.visibility_of_element_located((By.LINK_TEXT, "ログアウト"))
    )

def pokemon_entry(driver, email_address):
    """ポケモンに応募"""
    logging.info(f"{email_address}の応募画面に遷移しました")
    driver.get("https://www.irisplaza.co.jp/index.php?KB=pokeca-entry")
    for i in range(1, 8):
        checkbox = driver.find_element(By.CSS_SELECTOR, f'input[type="checkbox"][name="choice[{i}]"]')
        if not checkbox.is_selected():
            checkbox.click()
    WebDriverWait(driver, 30).until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="submit"][value="選択したBOXで応募する"]'))).click()
    # 応募結果画面まで待機
    WebDriverWait(driver, 30).until(EC.visibility_of_element_located((By.CLASS_NAME, "thanks")))
    logging.info(f"{email_address}の応募結果画面に遷移しました")