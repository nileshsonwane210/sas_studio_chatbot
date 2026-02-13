import random

from src.tests.ui.test_base import TestBase
from src.pages.ui.homePage import HomePage


class TestCreateOpenLibrary(TestBase):

    """ the user creates library for basline folder in Files section and validates the same by opening the tables
    created under the library section """
    def test_create_open_library(self):
        LIBRARY_NAME = "LIB"+str(random.randint(1000, 9999))
        home_page = HomePage(self.page)
        home_page.select_pane(home_page.SERVER_FILES_AND_FOLDERS)
        home_page.expand_files_section()
        home_page.create_library(self.BASELINE_FOLDER_NAME, LIBRARY_NAME)
        home_page.select_pane(home_page.LIBRARIES)
        home_page.expand_my_library()
        assert home_page.is_library_created(LIBRARY_NAME)
        home_page.expand_library(LIBRARY_NAME)
        home_page.open_table_under_expanded_lib()
        assert home_page.is_lib_table_open(LIBRARY_NAME)

