from playui.helper.actions import Actions


class BasePage:

    def __init__(self, page):
        self.page = page
        self.action = Actions(page)