"""Run against a local static server: python tests/smoke.py"""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width":390,"height":844}, device_scale_factor=1)
    errors=[]
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('dialog', lambda dialog: dialog.accept())
    page.goto('http://127.0.0.1:8089')
    page.locator('#add').click()
    page.locator('#name').fill('Test Person')
    page.locator('#handle').fill('@example')
    page.locator('#url').fill('https://example.com/profile')
    page.locator('#reason').fill('<img src=x onerror=alert(1)> shared interests')
    page.locator('#personForm button[type=submit]').click()
    assert page.locator('.card').count()==1
    assert page.locator('.card img').count()==0
    page.reload()
    assert page.locator('.card').count()==1
    page.locator('#add').click()
    page.locator('#name').fill('Duplicate')
    page.locator('#handle').fill('EXAMPLE')
    page.locator('#reason').fill('Duplicate check')
    page.locator('#personForm button[type=submit]').click()
    assert page.locator('#formError').inner_text()
    page.locator('#close').click()
    page.locator('.actions button').click()
    assert page.locator('#todayCount').inner_text()=='1'
    page.locator('[data-tab=following]').click()
    page.locator('.actions button').click()
    page.locator('[data-tab=review]').click()
    page.locator('.actions button').first.click()
    assert page.locator('#todayCount').inner_text()=='1'
    page.locator('[data-tab=following]').click()
    page.locator('.actions button').click()
    page.locator('[data-tab=review]').click()
    page.locator('.actions button').last.click()
    assert page.locator('#todayCount').inner_text()=='2'
    page.locator('[data-tab=all]').click()
    assert page.locator('.card').count()==1
    page.locator('#search').fill('no match')
    assert page.locator('.card').count()==0
    page.locator('#search').fill('')
    with page.expect_download() as download:
        page.locator('#export').click()
    path=download.value.path()
    backup=json.loads(Path(path).read_text(encoding='utf-8'))
    assert backup['people'][0]['status']=='unfollowed'
    page.locator('.subactions button').last.click()
    assert page.locator('.card').count()==0
    page.locator('#import').set_input_files(path)
    page.wait_for_function("document.querySelectorAll('.card').length === 1")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.screenshot(path='mobile-preview.png',full_page=True)
    page.set_viewport_size({'width':1280,'height':900})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors, errors
    browser.close()
    print('PASS: mobile/desktop, create, duplicate, persistence, safe text, status transitions, search, export/import, no page errors')
