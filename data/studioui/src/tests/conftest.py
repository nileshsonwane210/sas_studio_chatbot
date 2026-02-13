import pytest
from playwright.sync_api import sync_playwright
from playui.util.readProperties import ReadConfig
from playui.util.loggerUtils import Log
from src.pages.ui.loginPage import LoginPage


def open_application(request, browser, url, host, port):
    global playwright
    playwright = sync_playwright().start()
    global ui_test
    ui_test = True
    global context

    if browser == "chrome":
        Log.loggen().info("Launching Chrome browser......")
        browser = playwright.chromium.launch(channel="chrome", headless=False, args=["--start-maximized"])
    elif browser == "firefox":
        Log.loggen().info("Launching FireFox Browser.....")
        browser = playwright.firefox.launch(channel="firefox", headless=True, args=["--start-maximized"])
    elif browser == "msedge":
        browser = playwright.chromium.launch(channel="msedge", headless=True, args=["--start-maximized"])
    else:
        Log.loggen().info("Launching browser from else condition......")
        browser = playwright.chromium.launch(channel="chrome", headless=False, args=["--start-maximized"])
    context = browser.new_context(record_video_dir="./videos/", ignore_https_errors=True)
    page = context.new_page()
    page.set_default_timeout(200000)
    page.wait_for_timeout(2000)
    if url:
        page.goto(url)
        title = page.title()
        print("after goto ", title)
    else:
        Log.loggen().info("enter url")
        page.goto(ReadConfig.get_url())
        title = page.title()
        print("after goto ", title)
        Log.loggen().info(ReadConfig.get_url())
    request.cls.page = page
    return page


@pytest.fixture(scope="function")
def setup(request, browser, url, username, password, host, port):
    """_summary_
    Args:
        run_before_and_after_tests (_type_): _description_
        request (_type_): _description_
        browser (type str): browser name in lower case
        url (type str): application url
        host (type str): host name
        username (type str): login user name
        password (type str): login password
        port (type str): port number
        ui_user (type str): ui test user
    """
    page = open_application(request, browser, url, host, port)
    global fixture_name
    fixture_name = "setup"
    try:
        if username:
            page.fill('#username', username)
        else:
            lp = LoginPage(request.cls.page)
            Log.loggen().info("enter user name: " + ReadConfig.get_admin_username())
            lp.wait_to_load_base_page()
            lp.enter_user_name(ReadConfig.get_admin_username())
            print(ReadConfig.get_admin_username())
        request.cls.page = page
        if password:
            page.fill("#password", password)
        else:
            Log.loggen().info("enter password: " + ReadConfig.get_admin_password())
            lp.enter_password(ReadConfig.get_admin_password())

        request.cls.page = page
        lp.click_on_submit_button()
    except Exception as e:
        print(f"Exception occurred: {e}")
    finally:
        yield page
        page.close()
        context.close()
        playwright.stop()


def pytest_addoption(parser):
    """this method is use for add command line option.
    we can give browser, url, username, password, host and port from terminal.
    eg. pytest --browser_type chrome

    """
    parser.addoption("--browser_type")
    parser.addoption("--url")
    parser.addoption("--username")
    parser.addoption("--password")
    parser.addoption("--host")
    parser.addoption("--port")


@pytest.fixture(scope="class", autouse=True)
def browser(request):
    return request.config.getoption("--browser_type")


@pytest.fixture(scope="class", autouse=True)
def url(request):
    return request.config.getoption("--url")


@pytest.fixture(scope="class", autouse=True)
def host(request):
    return request.config.getoption("--host")


@pytest.fixture(scope="class", autouse=True)
def username(request):
    return request.config.getoption("--username")


@pytest.fixture(scope="class", autouse=True)
def password(request):
    return request.config.getoption("--password")


@pytest.fixture(scope="class", autouse=True)
def port(request):
    return request.config.getoption("--port")
