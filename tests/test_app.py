import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

APP_URL = os.getenv("APP_URL", "http://notes-app:5000")


@pytest.fixture()
def driver():
    opts = Options()
    opts.binary_location = "/usr/bin/chromium"
    for arg in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"):
        opts.add_argument(arg)
    drv = webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=opts)
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


def test_homepage_loads(driver):
    driver.get(APP_URL)
    assert "Notes App" in driver.title
    assert driver.find_element(By.ID, "heading").text == "Notes App"


def test_add_note_is_saved_in_database(driver):
    text = "jenkins-test-" + uuid.uuid4().hex[:8]
    driver.get(APP_URL)
    driver.find_element(By.ID, "note").send_keys(text)
    driver.find_element(By.ID, "add-btn").click()
    items = [e.text for e in driver.find_elements(By.CSS_SELECTOR, "li.note-item")]
    assert text in items


def test_note_persists_after_reload(driver):
    text = "persist-" + uuid.uuid4().hex[:8]
    driver.get(APP_URL)
    driver.find_element(By.ID, "note").send_keys(text)
    driver.find_element(By.ID, "add-btn").click()
    driver.get(APP_URL)
    assert text in driver.page_source
