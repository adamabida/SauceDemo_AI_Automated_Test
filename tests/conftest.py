'Collect and execute approved cases only; never simulate passing results.'
import json
import os
from pathlib import Path
import pytest
from sauce_ai.config import REPORTS, DATA
from sauce_ai.storage import Store
from sauce_ai.validation import executable


def pytest_addoption(parser):
    parser.addoption('--plan',default=None,help='JSON plan created after validation.')
    parser.addoption('--browser',choices=('chrome','firefox'),default='chrome')
    parser.addoption('--headed',action='store_true',help='Show browser windows.')


def pytest_generate_tests(metafunc):
    if 'case' not in metafunc.fixturenames:
        return
    from sauce_ai.runner import expand_cases
    suite=Path(metafunc.module.__file__).parent.name
    path=metafunc.config.getoption('--plan')
    if path:
        plan=json.loads(Path(path).read_text(encoding='utf-8'))
        cases=plan['executions']
        for case in cases:
            executable(case,plan['stories'])
    else:
        store=Store()
        approved=[c for c in store.cases() if c.get('status')=='approved' and c.get('automation_id')]
        for c in approved:
            executable(c,store.stories())
        cases=expand_cases(approved,metafunc.config.getoption('--browser'))
    selected=[c for c in cases if c['suite']==suite]
    if not selected:
        raise pytest.UsageError('No approved test cases for '+suite+'. Initialize and review cases in the interface.')
    metafunc.parametrize('case',selected,ids=[c['execution_id'] for c in selected])


@pytest.fixture
def driver(case,request):
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service as ChromeService
    from selenium.webdriver.firefox.service import Service as FirefoxService
    os.environ.setdefault('SE_CACHE_PATH',str(DATA/'selenium-cache'))
    browser=case['browser']
    headed=request.config.getoption('--headed') or os.getenv('SELENIUM_HEADLESS','true').lower()=='false'
    if browser=='chrome':
        options=webdriver.ChromeOptions()
        if not headed:
            options.add_argument('--headless=new')
        options.add_argument('--window-size=1440,1000')
        options.add_experimental_option('prefs',{'credentials_enable_service':False,'profile.password_manager_enabled':False,
                                                'profile.password_manager_leak_detection':False})
                                                                                           
        options.add_argument('--disable-search-engine-choice-screen')
        service=ChromeService(executable_path=os.environ['CHROMEDRIVER']) if os.getenv('CHROMEDRIVER') else ChromeService()
        instance=webdriver.Chrome(options=options,service=service)
    else:
        options=webdriver.FirefoxOptions()
        if not headed:
            options.add_argument('-headless')
        service=FirefoxService(executable_path=os.environ['GECKODRIVER']) if os.getenv('GECKODRIVER') else FirefoxService()
        instance=webdriver.Firefox(options=options,service=service)
    request.node._driver=instance
    request.node.user_properties.append(('browser_version',instance.capabilities.get('browserVersion','unknown')))
    try:
        instance.set_page_load_timeout(30)
        instance.set_script_timeout(15)
        instance.set_window_size(1440,1000)
        if case.get('viewport'):
            w,h=case['viewport']
            if browser=='chrome':
                instance.execute_cdp_cmd('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':1,'mobile':False})
            else:
                instance.set_window_size(w,h)
                dw,dh=instance.execute_script('return [outerWidth-innerWidth,outerHeight-innerHeight]')
                instance.set_window_size(w+dw,h+dh)
            assert instance.execute_script('return innerWidth')==w, 'The requested CSS viewport size was not obtained.'
        yield instance
    finally:
        instance.quit()
        request.node._driver=None


@pytest.fixture
def page(driver):
    from sauce_ai.pages import ShopPage
    return ShopPage(driver)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item,call):
    outcome=yield
    report=outcome.get_result()
    case=getattr(item,'callspec',None)
    if not case or 'case' not in case.params:
        return
    spec=case.params['case']
    report.user_properties.extend((k,str(spec[k])) for k in ('execution_id','id','automation_id','browser','suite'))
    report.user_properties.append(('viewport',str(spec.get('viewport','desktop'))))
    if report.failed:
        driver=getattr(item,'_driver',None)
        if driver:
            directory=Path(os.getenv('RUN_DIRECTORY',str(REPORTS/'direct')))
            directory.mkdir(parents=True,exist_ok=True)
            filename=spec['execution_id']+'-'+report.when+'.png'
            try:
                driver.save_screenshot(str(directory/filename))
                report.user_properties.append(('screenshot',filename))
            except Exception:
                pass                                                             
