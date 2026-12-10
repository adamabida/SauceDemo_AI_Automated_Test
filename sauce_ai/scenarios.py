'Business assertions separated from Page Object selectors and interactions.'
import os
import time
from decimal import Decimal, ROUND_HALF_UP
from .catalog import CATALOG
from .pages import LoginPage

BACKPACK='Sauce Labs Backpack'
BIKE='Sauce Labs Bike Light'


def functional(aid,p):
    case=CATALOG[aid]
    if aid in ('login_valid','wrong_password','unknown_user','locked_user','empty_both','empty_username','empty_password'):
        login=LoginPage(p.driver)
        login.open()
        login.login(**case['test_data'])
        if aid=='login_valid':
            p.url('inventory.html')
            assert p.text('title')=='Products'
        else:
            assert case['expected_result'] in login.text('error')
            assert not p.driver.current_url.endswith('/inventory.html')
            assert login.visible('login-button').is_enabled()
        return
    if aid.startswith('checkout_') and aid[-3:] in ('000','001','010','011','100','101','110','111'):
        p.logged_in()
        p.add_backpack()
        p.checkout()
        p.information(case['test_data'])
        if aid.endswith('111'):
            p.url('checkout-step-two.html')
            assert p.text('title')=='Checkout: Overview'
        else:
            assert case['expected_result']==p.text('error')
            p.url('checkout-step-one.html')
        return
    if aid in ('checkout_totals','checkout_cancel_overview','checkout_finish'):
        p.overview(two=aid=='checkout_totals')
        if aid=='checkout_totals':
            prices=[Decimal(e.text.replace('$','').strip()) for e in p.all('.cart_item .inventory_item_price')]
            subtotal=sum(prices,Decimal('0'))
            tax=(subtotal*Decimal('0.08')).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
            assert subtotal==Decimal('39.98')
            assert p.amount('subtotal-label')==subtotal
            assert p.amount('tax-label')==tax==Decimal('3.20')
            assert p.amount('total-label')==subtotal+tax==Decimal('43.18')
        elif aid=='checkout_cancel_overview':
            p.click('cancel')
            p.url('inventory.html')
            assert p.badge()==1
            p.cart()
            assert p.cart_names()==[BACKPACK]
        else:
            p.finish()
            p.click('back-to-products')
            p.url('inventory.html')
            assert p.badge()==0
        return
    p.logged_in()
    if aid=='logout':
        p.driver.find_element('id','react-burger-menu-btn').click()
        p.click('logout-sidebar-link')
        p.visible('login-button')
        assert p.driver.current_url.rstrip('/')== 'https://www.saucedemo.com'
    elif aid=='inventory_loaded':
        assert len(p.names())==6 and len(set(p.names()))==6
        assert len(p.prices())==6 and all(v>0 for v in p.prices())
        assert len(p.all('.inventory_item button'))==6
    elif aid.startswith('sort_'):
        names_before=set(p.names())
        p.sort(case['test_data']['sort'])
        values=p.names() if aid in ('sort_az','sort_za') else p.prices()
        assert len(values)==6 and set(p.names())==names_before
        assert values==sorted(values,reverse=aid in ('sort_za','sort_hilo'))
    elif aid=='product_details':
        p.driver.find_element('id','item_4_title_link').click()
        p.url('inventory-item.html?id=4'.split('?')[0])
        assert p.text('inventory-item-name')==BACKPACK
        assert Decimal(p.text('inventory-item-price').replace('$','').strip())==Decimal('29.99')
        p.click('back-to-products')
        p.url('inventory.html')
    elif aid=='checkout_cancel_info':
        p.add_backpack()
        p.checkout()
        p.click('cancel')
        p.url('cart.html')
        assert p.cart_names()==[BACKPACK]
    elif aid.startswith('cart_'):
        if aid!='cart_empty':
            p.add_backpack()
        if aid=='cart_add_two':
            p.add_bike()
        p.cart()
        if aid=='cart_add_one':
            assert p.cart_names()==[BACKPACK] and p.badge()==1
            assert Decimal(p.text('inventory-item-price').replace('$','').strip())==Decimal('29.99')
            assert p.all('.cart_quantity')[0].text=='1'
        elif aid=='cart_add_two':
            assert set(p.cart_names())=={BACKPACK,BIKE} and p.badge()==2
        elif aid=='cart_remove_last':
            p.click('remove-sauce-labs-backpack')
            p.wait.until(lambda d:not p.cart_names())
            assert p.badge()==0
        elif aid=='cart_persist_refresh':
            p.driver.refresh()
            p.visible('checkout')
            assert p.cart_names()==[BACKPACK] and p.badge()==1
        elif aid=='cart_continue':
            p.click('continue-shopping')
            p.url('inventory.html')
            assert p.badge()==1
        elif aid=='cart_empty':
            assert not p.cart_names() and p.badge()==0
        else:
            raise ValueError('Unknown cart scenario: '+aid)
    else:
        raise ValueError('Unknown functional scenario: '+aid)


def execute(aid,p,record):
    suite=CATALOG[aid]['suite']
    if suite=='functional':
        functional(aid,p)
    elif suite=='cross_browser':
        functional({'cross_login':'login_valid','cross_cart':'cart_add_two','cross_checkout':'checkout_finish'}[aid],p)
    elif suite=='responsive':
        login=LoginPage(p.driver)
        login.open()
        login.assert_layout('username','password','login-button')
        login.login()
        p.url('inventory.html')
        p.assert_layout('product-sort-container','add-to-cart-sauce-labs-backpack')
        p.add_backpack()
        p.checkout()
        p.assert_layout('firstName','lastName','postalCode','continue','cancel')
        p.information()
        p.url('checkout-step-two.html')
        p.assert_layout('finish','cancel')
        p.finish()
        p.assert_layout('back-to-products')
        record('css_viewport',p.driver.execute_script('return [innerWidth,innerHeight]'))
    elif aid in ('performance_login','performance_checkout'):
        budget=float(os.getenv('LOGIN_BUDGET_SECONDS','15') if aid.endswith('login') else os.getenv('CHECKOUT_BUDGET_SECONDS','30'))
        started=time.perf_counter()
        functional('login_valid' if aid.endswith('login') else 'checkout_finish',p)
        duration=time.perf_counter()-started
        record('journey_seconds',round(duration,3))
        record('budget_seconds',budget)
        assert duration<=budget, f'Journey {duration:.2f}s > local budget {budget:.2f}s'
    elif aid=='robustness_cart':
        p.logged_in()
        for _ in range(3):
            p.add_backpack()
            p.click('remove-sauce-labs-backpack')
            p.wait.until(lambda d:p.badge()==0)
        p.cart()
        assert not p.cart_names()
    elif aid=='robustness_refresh':
        p.logged_in()
        p.add_backpack()
        p.cart()
        for _ in range(3):
            p.driver.refresh()
            p.visible('checkout')
            assert p.cart_names()==[BACKPACK] and p.badge()==1
    else:
        raise ValueError('Unknown scenario: '+aid)
