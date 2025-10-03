# tests/test_hw3_itcareerhub.py
import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = "https://itcareerhub.de/ru"


# ===================== Браузер =====================
@pytest.fixture
def driver():
    opts = Options()
    opts.add_argument("--start-maximized")
    # opts.add_argument("--headless=new")  # при необходимости
    drv = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=opts)
    drv.implicitly_wait(2)
    yield drv
    drv.quit()


def wait_ready(drv, timeout=25):
    WebDriverWait(drv, timeout).until(lambda d: d.execute_script("return document.readyState") == "complete")


# ===================== Cookie killer =====================
def cookie_banner_present(drv) -> bool:
    return (
        len(drv.find_elements(By.CSS_SELECTOR, "[class*='t972']")) > 0
        or len(drv.find_elements(By.XPATH, "//*[contains(translate(., 'COOKIEcookie', 'cookiecookie'),'cookie')]")) > 0
    )


def close_cookie_banner(drv):
    end = time.time() + 7
    while time.time() < end and cookie_banner_present(drv):
        candidates = [
            (By.XPATH, "//button[contains(@class,'t972__accept-btn')]"),
            (By.XPATH, "//div[contains(@class,'t972')]//button"),
            (By.XPATH,
             "//button[.//span[translate(normalize-space(.),"
             "'abcdefghijklmnopqrstuvwxyzабвгдеёжзийклмнопрстуфхцчшщьыъэюя',"
             "'ABCDEFGHIJKLMNOPQRSTUVWXYZАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЬЫЪЭЮЯ')='ПОДТВЕРДИТЬ']]"),
        ]
        clicked = False
        for by, loc in candidates:
            for b in drv.find_elements(by, loc):
                try:
                    drv.execute_script("arguments[0].scrollIntoView({block:'center'});", b)
                    drv.execute_script("arguments[0].click();", b)  # кликаем через JS
                    time.sleep(0.2)
                    clicked = True
                    break
                except Exception:
                    continue
            if clicked:
                break
        time.sleep(0.1)

    if cookie_banner_present(drv):
        drv.execute_script("""
            [...document.querySelectorAll("[class*='t972']")].forEach(n=>n.remove());
            [...document.querySelectorAll("[id*='cookie'],[class*='cookie'],[data-popup*='cookie']")]
              .forEach(n=>n.remove());
        """)
        time.sleep(0.1)


def open_home_and_close_cookies(drv):
    drv.get(BASE_URL)
    wait_ready(drv)
    close_cookie_banner(drv)


# ===================== Тесты =====================
def test_logo_and_menu(driver):
    open_home_and_close_cookies(driver)

    # ЛОГО: больше НЕ ограничиваемся тегом <header> (у Tilda его может не быть)
    logo = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "img.tn-atom__img.t-img.loaded"))
    )
    assert logo.is_displayed()

    # МЕНЮ — простой и стабильный вариант
    for text in ["Программы", "Способы оплаты", "Новости", "О нас", "Отзывы", "Контакты"]:
        el = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.LINK_TEXT, text))
        )
        assert el.is_displayed(), f"Нет ссылки меню: {text}"


def test_language_switch(driver):
    open_home_and_close_cookies(driver)

    def first_visible_xpath(xpath: str):
        els = driver.find_elements(By.XPATH, xpath)
        for e in els:
            if e.is_displayed():
                return e
        return None

    # RU — по href/атрибутам, фоллбэк по тексту ("ru" или "ру")
    ru = WebDriverWait(driver, 12).until(
        lambda d: first_visible_xpath(
            "//*/a[contains(@href,'/ru') or @hreflang='ru' or contains(@href,'lang=ru')]"
            " | //*/button[contains(@href,'/ru') or @hreflang='ru' or contains(@href,'lang=ru')]"
            " | //*[self::a or self::button][normalize-space(.)='ru' or normalize-space(.)='ру']"
        )
    )

    # DE — по href/атрибутам, фоллбэк по тексту ("de" или "де")
    de = WebDriverWait(driver, 12).until(
        lambda d: first_visible_xpath(
            "//*/a[contains(@href,'/de') or contains(@href,'lang=de') or @hreflang='de']"
            " | //*/button[contains(@href,'/de') or contains(@href,'lang=de') or @hreflang='de']"
            " | //*[self::a or self::button][normalize-space(.)='de' or normalize-space(.)='де']"
        )
    )

    assert ru is not None and ru.is_displayed(), "Переключатель RU не виден"
    assert de is not None and de.is_displayed(), "Переключатель DE не виден"




def test_phone_and_text(driver):
    open_home_and_close_cookies(driver)

    # Телефон — как раньше
    try:
        phone = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "a[href^='tel:']"))
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", phone)
        try:
            phone.click()
        except Exception:
            pass
    except Exception:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, "a[href^='tel:']")))

    target = "Если вы не дозвонились, заполните форму на сайте. Мы свяжемся с вами"
    message = WebDriverWait(driver, 12).until(
        EC.visibility_of_element_located((By.XPATH, f"//*[contains(normalize-space(.), '{target}')]"))
    )
    assert message.is_displayed()
