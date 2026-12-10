'SauceDemo requirements and automation contracts. The automation_id registry follows the reference repository design; all scenarios target SauceDemo.'
from itertools import product


STORIES = [
    {'id': 'US-01', 'title': 'Authentication',
     'story': "As a customer, I want to sign in and sign out to access the catalogue.",
     'criteria': {'AC-01-1': 'A valid standard account opens the catalogue.',
                  'AC-01-2': 'An unknown username or incorrect password displays an error.',
                  'AC-01-3': 'The locked_out_user account is rejected with a locked-account message.',
                  'AC-01-4': 'Username and Password are required; Username is checked first.',
                  'AC-01-5': 'Logout returns to the login form.'},
     'rules': ['Demo accounts only; published password: secret_sauce.',
               'No registration, password reset, or length limit is specified.']},
    {'id': 'US-02', 'title': 'Catalogue and sorting',
     'story': 'As a customer, I want to browse and sort products to choose an item.',
     'criteria': {'AC-02-1': 'The standard catalogue shows six items with names, prices, and cart buttons.',
                  'AC-02-2': 'All four sorting options order every name or price in the selected direction.',
                  'AC-02-3': 'The Backpack detail keeps its name and price and allows returning to the catalogue.'},
     'rules': ['Scope: the standard catalogue, excluding the dynamic catalogue.', 'Prices are expressed in USD.']},
    {'id': 'US-03', 'title': 'Cart',
     'story': 'As a customer, I want to add and remove items to prepare my order.',
     'criteria': {'AC-03-1': 'Adding one item shows its name, price, quantity 1, and badge 1.',
                  'AC-03-2': 'Two different items produce two cart rows and badge 2.',
                  'AC-03-3': 'Removing the last item empties the cart and removes the badge.',
                  'AC-03-4': 'Refreshing preserves cart items.',
                  'AC-03-5': 'Continue Shopping returns to the catalogue without losing items.',
                  'AC-03-6': 'An initially empty cart shows no rows and no badge.'},
     'rules': ['One click adds one unit per product; quantity cannot be entered.',
               'The tested item-count boundaries are zero, one, and two.']},
    {'id': 'US-04', 'title': 'Customer information',
     'story': 'As a customer, I want to enter my first name, last name, and postal code to continue.',
     'criteria': {'AC-04-1': 'All three fields are required; error priority is first name, last name, then postal code.',
                  'AC-04-2': 'When all three fields are provided, the order overview is accessible.',
                  'AC-04-3': 'Cancel returns to the cart with its items preserved.'},
     'rules': ['Decision table: all eight combinations of present or missing values for the three fields.',
               'No undocumented postal format or maximum length is imposed.']},
    {'id': 'US-05', 'title': 'Order confirmation',
     'story': 'As a customer, I want to review and confirm my demo order.',
     'criteria': {'AC-05-1': 'Subtotal equals the sum of item prices; tax is 8% rounded to cents; total = subtotal + tax.',
                  'AC-05-2': 'Cancel on the overview returns to the catalogue and preserves the cart.',
                  'AC-05-3': 'Finish displays Thank you for your order! and empties the cart.'},
     'rules': ['The 8% tax is a reference rule for this scope, consistent with the observed journey.',
               'This is a demonstration site without real payment.']},
    {'id': 'US-06', 'title': 'Compatibility and service quality',
     'story': 'As a customer, I want to complete my journey across different browsers and screen sizes.',
     'criteria': {'AC-06-1': 'Login, cart, and checkout work on Chrome and Firefox.',
                  'AC-06-2': 'The journey and its controls remain usable at 375×812, 768×1024, and 1440×900 CSS pixels without horizontal overflow.',
                  'AC-06-3': 'Login and checkout stay within the configured exploratory time budgets.',
                  'AC-06-4': 'Repeated additions, removals, and refreshes preserve a consistent state.'},
     'rules': ['Local exploratory budgets: login 15 s, checkout 30 s; these are not Sauce Labs SLAs.',
               'Sequential low-volume execution; no load testing of the public service.',
               'User-journey measurements include browser and network time.']}
]

CATALOG = {}


def add(aid, story, ac, objective, expected, steps, data=None, kind='positive',
        technique='equivalence_partitioning', suite='functional'):
    fixture={'username':'standard_user','password':'secret_sauce'}
    if aid.startswith('checkout_') or aid in ('cross_checkout','responsive_journey','performance_checkout'):
        fixture.update(first_name='Test',last_name='Student',postal_code='3000')
    if aid.startswith(('cart_','checkout_','robustness_')) or aid in ('cross_cart','cross_checkout','responsive_journey','performance_checkout','product_details'):
        fixture['products']=[] if aid=='cart_empty' else ['Sauce Labs Backpack']
    if aid in ('cart_add_two','checkout_totals','cross_cart'):
        fixture['products']=['Sauce Labs Backpack','Sauce Labs Bike Light']
    fixture.update(data or {})
    CATALOG[aid] = {'id': 'TC-' + aid.upper(), 'automation_id': aid,
        'user_story_id': story, 'acceptance_criterion': ac, 'objective': objective,
        'preconditions': 'Fresh browser session; SauceDemo is reachable; standard catalogue.',
        'test_data': fixture, 'steps': steps, 'expected_result': expected,
        'test_type': kind, 'technique': technique, 'suite': suite}


for aid, user, password, expected, kind, ac in [
    ('login_valid', 'standard_user', 'secret_sauce', 'The catalogue is visible.', 'positive', 'AC-01-1'),
    ('wrong_password', 'standard_user', 'incorrect', 'Username and password do not match', 'negative', 'AC-01-2'),
    ('unknown_user', 'unknown_student', 'secret_sauce', 'Username and password do not match', 'negative', 'AC-01-2'),
    ('locked_user', 'locked_out_user', 'secret_sauce', 'Sorry, this user has been locked out.', 'negative', 'AC-01-3'),
    ('empty_both', '', '', 'Username is required', 'negative', 'AC-01-4'),
    ('empty_username', '', 'secret_sauce', 'Username is required', 'negative', 'AC-01-4'),
    ('empty_password', 'standard_user', '', 'Password is required', 'negative', 'AC-01-4')]:
    add(aid, 'US-01', ac, 'Verify scenario ' + aid, expected,
        ['Open the login page.', 'Enter the specified data.', 'Click Login and check the result.'],
        {'username': user, 'password': password}, kind,
        'boundary_value_analysis' if aid.startswith('empty') else 'equivalence_partitioning')
add('logout', 'US-01', 'AC-01-5', 'Sign out.', 'The login form is visible.',
    ['Sign in.', 'Open the menu.', 'Click Logout.'], technique='state_transition')
add('inventory_loaded', 'US-02', 'AC-02-1', 'Check the standard catalogue.',
    'Six products have names, positive prices, and cart buttons.', ['Sign in.', 'Inspect the six product cards.'])
for aid, option in [('sort_az', 'az'), ('sort_za', 'za'), ('sort_lohi', 'lohi'), ('sort_hilo', 'hilo')]:
    add(aid, 'US-02', 'AC-02-2', 'Sort products: ' + option,
        'All six items are correctly ordered and no product disappears.',
        ['Sign in.', 'Select the specified sorting option.', 'Compare the list against an independent sort.'], {'sort': option})
add('product_details', 'US-02', 'AC-02-3', 'View product details.',
    'Backpack: Sauce Labs Backpack, USD 29.99; return to the catalogue.',
    ['Sign in.', 'Open the Backpack.', 'Check the name and price.', 'Click Back to products.'])
for aid, ac, objective, expected, steps, technique in [
    ('cart_add_one','AC-03-1','Add one item.','Backpack, USD 29.99, quantity 1, and badge 1.', ['Add Backpack.','Open the cart.'], 'boundary_value_analysis'),
    ('cart_add_two','AC-03-2','Add two items.','Backpack and Bike Light; two rows and badge 2.', ['Add Backpack and Bike Light.','Open the cart.'], 'equivalence_partitioning'),
    ('cart_remove_last','AC-03-3','Remove the last item.','No rows and no badge.', ['Add Backpack.','Open the cart.','Remove Backpack.'], 'boundary_value_analysis'),
    ('cart_persist_refresh','AC-03-4','Preserve the cart after refreshing.','Backpack and badge 1 remain visible.', ['Add Backpack.','Open the cart.','Refresh the page.'], 'state_transition'),
    ('cart_continue','AC-03-5','Return to products.','The catalogue is visible and badge 1 is preserved.', ['Add Backpack.','Open the cart.','Click Continue Shopping.'], 'state_transition'),
    ('cart_empty','AC-03-6','View an initially empty cart.','No rows and no badge.', ['Open the cart without adding products.'], 'boundary_value_analysis')]:
    add(aid,'US-03',ac,objective,expected,['Sign in.']+steps,technique=technique)
for flags in product((0, 1), repeat=3):
    bits=''.join(map(str,flags))
    values=dict(zip(('first_name','last_name','postal_code'),
                    (v if flag else '' for v,flag in zip(('Test','Student','3000'),flags))))
    missing=next((name for name,flag in zip(('First Name','Last Name','Postal Code'),flags) if not flag),None)
    add('checkout_'+bits,'US-04','AC-04-1' if missing else 'AC-04-2',
        'First name/last name/postal code combination: '+bits,
        'Error: '+missing+' is required' if missing else 'Checkout: Overview is visible.',
        ['Sign in and add Backpack.','Open Checkout.','Enter the three specified values.','Click Continue.'],
        values,'negative' if missing else 'positive','decision_table')
add('checkout_cancel_info','US-04','AC-04-3','Cancel customer information.',
    'Your Cart remains visible with Backpack.', ['Sign in and add Backpack.','Open Checkout.','Click Cancel.'],technique='state_transition')
add('checkout_totals','US-05','AC-05-1','Check the amounts for two items.',
    'Subtotal USD 39.98; tax USD 3.20; total USD 43.18.',
    ['Sign in.','Add Backpack and Bike Light.','Enter customer information.','Compare amounts with an independent calculation.'])
add('checkout_cancel_overview','US-05','AC-05-2','Cancel the order overview.',
    'The catalogue is visible and the cart retains Backpack.', ['Reach the order overview with Backpack.','Click Cancel.'],technique='state_transition')
add('checkout_finish','US-05','AC-05-3','Complete an order.',
    'Thank you for your order!; no badge; returning to products is possible.',
    ['Reach the order overview with Backpack.','Click Finish.','Click Back Home.'],technique='state_transition')
for aid, objective in [('cross_login','Cross-browser login'),('cross_cart','Cross-browser cart'),('cross_checkout','Cross-browser checkout')]:
    add(aid,'US-06','AC-06-1',objective,'The journey succeeds on Chrome and Firefox.',
        ['Create separate Chrome and Firefox sessions.','Execute the specified journey.'],suite='cross_browser')
add('responsive_journey','US-06','AC-06-2','Journey across three screen sizes.',
    'No horizontal overflow; controls stay within the viewport; order confirmed.',
    ['Set the CSS viewport size.','Sign in.','Add a product.','Complete an order.'],
    {'viewports': [[375,812],[768,1024],[1440,900]]},suite='responsive')
for aid, ac, objective, expected in [
    ('performance_login','AC-06-3','Measure login time.','Duration within LOGIN_BUDGET_SECONDS (default 15 s).'),
    ('performance_checkout','AC-06-3','Measure the full journey.','Duration within CHECKOUT_BUDGET_SECONDS (default 30 s).'),
    ('robustness_cart','AC-06-4','Repeat three add/remove cycles.','The badge alternates between 1 and absent; the final cart is empty.'),
    ('robustness_refresh','AC-06-4','Refresh the cart three times.','The product and badge 1 are preserved after every refresh.')]:
    add(aid,'US-06',ac,objective,expected,['Sign in.','Execute and check the described journey.'],
        technique='robustness' if aid.startswith('robustness') else 'use_case',suite='performance')


def reference_cases():
    'Return authored reference cases, explicitly distinct from Gemini output.'
    return [dict(case, origin='reference', status='draft') for case in CATALOG.values()]
