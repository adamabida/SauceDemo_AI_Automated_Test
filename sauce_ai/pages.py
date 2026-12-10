'Selenium Page Objects with explicit waits. BasePage adapts the design in sami02042005/intelligent-software-testing-ai. See THIRD_PARTY.md for attribution. All selectors and journeys target SauceDemo.'
from decimal import Decimal
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from .config import BASE_URL


class BasePage:
    def __init__(self,driver,timeout=12):
        self.driver=driver
        self.wait=WebDriverWait(driver,timeout)

    def locator(self,testid):
        return By.CSS_SELECTOR, f'[data-test="{testid}"]'

    def visible(self,testid):
        return self.wait.until(EC.visibility_of_element_located(self.locator(testid)))

    def click(self,testid):
        self.wait.until(EC.element_to_be_clickable(self.locator(testid))).click()

    def fill(self,testid,value):
        element=self.visible(testid)
        element.clear()
        if value:
            element.send_keys(value)

    def text(self,testid):
        return self.visible(testid).text.strip()

    def all(self,css):
        return self.driver.find_elements(By.CSS_SELECTOR,css)

    def url(self,path):
        self.wait.until(lambda d: d.current_url.split('?')[0].endswith('/'+path))

    def assert_layout(self,*testids):
        width=self.driver.execute_script('return window.innerWidth')
        scroll=self.driver.execute_script('return document.documentElement.scrollWidth')
        assert scroll<=width+2, f'Horizontal overflow: {scroll}px for {width}px'
        for testid in testids:
            element=self.visible(testid)
            rect=self.driver.execute_script('const r=arguments[0].getBoundingClientRect(); return {x:r.x,right:r.right,width:r.width};',element)
            assert rect['width']>0 and rect['x']>=-2 and rect['right']<=width+2, f'Control outside the viewport: {testid}'
            assert element.is_enabled(), f'Disabled control: {testid}'


class LoginPage(BasePage):
    def open(self):
        self.driver.get(BASE_URL+'/')
        self.visible('username')

    def login(self,username='standard_user',password='secret_sauce'):
        self.fill('username',username)
        self.fill('password',password)
        self.click('login-button')


class ShopPage(BasePage):
    def logged_in(self):
        login=LoginPage(self.driver)
        login.open()
        login.login()
        self.url('inventory.html')
        self.wait.until(lambda d:len(self.all('.inventory_item'))==6)

    def add_backpack(self):
        self.click('add-to-cart-sauce-labs-backpack')
        self.wait.until(lambda d:self.badge()==1)

    def add_bike(self):
        self.click('add-to-cart-sauce-labs-bike-light')
        self.wait.until(lambda d:self.badge()==2)

    def badge(self):
        elements=self.all('[data-test="shopping-cart-badge"]')
        return int(elements[0].text) if elements else 0

    def cart(self):
        self.click('shopping-cart-link')
        self.url('cart.html')
        self.visible('checkout')

    def cart_names(self):
        return [e.text for e in self.all('.cart_item .inventory_item_name')]

    def names(self):
        return [e.text for e in self.all('.inventory_item .inventory_item_name')]

    def prices(self):
        return [Decimal(e.text.replace('$','').strip()) for e in self.all('.inventory_item .inventory_item_price')]

    def sort(self,value):
        Select(self.visible('product-sort-container')).select_by_value(value)

    def checkout(self):
        self.cart()
        self.click('checkout')
        self.url('checkout-step-one.html')
        self.visible('firstName')

    def information(self,data=None):
        values=data if data is not None else {'first_name':'Test','last_name':'Student','postal_code':'3000'}
        for field,testid in [('first_name','firstName'),('last_name','lastName'),('postal_code','postalCode')]:
            self.fill(testid,values[field])
        self.click('continue')

    def overview(self,two=False):
        self.logged_in()
        self.add_backpack()
        if two:
            self.add_bike()
        self.checkout()
        self.information()
        self.url('checkout-step-two.html')

    def finish(self):
        self.click('finish')
        self.url('checkout-complete.html')
        assert self.text('complete-header')=='Thank you for your order!'
        assert self.badge()==0

    def amount(self,testid):
        return Decimal(self.text(testid).split('$')[-1].strip())
