# QA HW3 — Selenium + Pytest (ITCareerHub)

**Python:** 3.10+  
**Сайт:** https://itcareerhub.de/ru

## Установка и запуск
```bash
pip install -r requirements.txt
pytest -s -v
```

## Что проверяет
- Логотип и меню: **Программы, Способы оплаты, Новости, О нас, Отзывы, Контакты**
- Переключатели языка **ru/de** (по ссылкам `/ru`, `/de`, а также `?lang=ru|de`)
- Иконка телефона / ссылка `tel:` и текст:  
  *«Если вы не дозвонились, заполните форму на сайте. Мы свяжемся с вами»*

## Структура
```text
tests/
└── test_hw3_itcareerhub.py
```
