import random

from src.tests.ui.test_base import TestBase
from src.pages.ui.homePage import HomePage


class TestCreateOpenLibrary(TestBase):

    """ test Creating/Opening File Shortcuts and Libraries from Folder Shortcut """
    def test_create_open_library(self):
        rand_num = random.randint(1000, 9999)
        FOLDER_SHORTCUT_NAME = "fs_baseline_" + str(rand_num)
        FILE_SHORTCUT_NAME = "FSPRG_" + str(random.randint(10, 99))
        LIBRARY_NAME = "LIB_"+str(rand_num)
        PRG_BASELINE_FILE_NAME = "Program_Baseline.sas"
        home_page = HomePage(self.page)

        # Create Folder shortcut and validate
        home_page.select_new_dropdwon_server_files_and_folders()
        home_page.select_folder_shortcut()
        home_page.add_details_to_folder_shortcut_save(FOLDER_SHORTCUT_NAME, self.LAX_BASELINE_DIR_PATH)
        assert home_page.is_folder_shortcut_created(FOLDER_SHORTCUT_NAME)

        # Create File Shortcut from folder shortcut and validate
        home_page.expand_folder_shortcut(FOLDER_SHORTCUT_NAME)
        home_page.create_file_shortcut(PRG_BASELINE_FILE_NAME, FOLDER_SHORTCUT_NAME, FILE_SHORTCUT_NAME)
        home_page.select_pane(home_page.FILE_SHORTCUTS)
        assert home_page.is_file_shortcut_created(FILE_SHORTCUT_NAME)

        # Create Lib from Folder shortcut and validate
        home_page.select_pane(home_page.SERVER_FILES_AND_FOLDERS)
        home_page.expand_folder_shortcut(FOLDER_SHORTCUT_NAME)
        home_page.create_library_from_shortcut(FOLDER_SHORTCUT_NAME, LIBRARY_NAME)
        home_page.select_pane(home_page.LIBRARIES)
        home_page.expand_my_library()
        assert home_page.is_library_created(LIBRARY_NAME)