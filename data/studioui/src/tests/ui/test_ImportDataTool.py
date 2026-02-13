import random

import pytest

from src.tests.ui.test_base import TestBase
from src.pages.ui.homePage import HomePage


class TestImportDataTool(TestBase):
    """ This test validates import Data tool functionality """

    @pytest.mark.smoke
    def test_import_data_tool(self):
        import_data_tool_file_lax = "Import Data LAX 2025.ctl"
        random_number = random.randint(1000, 9999)
        import_data_tool_file_lax_updated = f"Import Data LAX 2025_{random_number}.ctl"
        home_page = HomePage(self.page)
        # Open Server Files and Folder
        home_page.select_pane(home_page.SERVER_FILES_AND_FOLDERS)

        # Expand files section
        home_page.expand_files_section()

        # Click on provided 'baseline1' folder
        home_page.open_folder(self.BASELINE_FOLDER_NAME)

        # Close all open tabs
        home_page.close_all_open_tabs()

        # Open 'Import Data LAX 2025.ctl' file
        home_page.open_file(import_data_tool_file_lax)

        # Enter the existing worksheet name CUSTOMER in the import data tool
        home_page.enter_worksheet_name("CUSTOMER")

        # Run import data tool ctl file
        home_page.run_import_data_tool_ctl_file()

        # validate the rows and columns imported under the output data tab from CUSTOMER worksheet
        home_page.validate_rows_columns_imported_under_output_data_tab(77, 12)

        # Enter the existing worksheet name Country in the import data tool
        home_page.enter_worksheet_name("COUNTRY")

        # Run import data tool ctl file
        home_page.run_import_data_tool_ctl_file()

        # validate the rows and columns imported under the output data tab from CUSTOMER worksheet
        home_page.validate_rows_columns_imported_under_output_data_tab(7, 6)

        # Save the import data tool ctl file with the updated name
        home_page.save_as_cqy_file(self.BASELINE_FOLDER_NAME, import_data_tool_file_lax_updated)

        # Close all open tabs
        home_page.close_all_open_tabs()

        # Reopen the updated CTL file
        home_page.open_file(import_data_tool_file_lax_updated)

        # Run import data tool ctl file
        home_page.run_import_data_tool_ctl_file()

        # validate the rows and columns imported under the output data tab from CUSTOMER worksheet
        home_page.validate_rows_columns_imported_under_output_data_tab(7, 6)
