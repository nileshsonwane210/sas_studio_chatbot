import random

import pytest

from src.tests.ui.test_base import TestBase
from src.pages.ui.homePage import HomePage


class TestQueryTool(TestBase):

    """ This test validates query tool filter functionality and query update """
    @pytest.mark.smoke
    def test_query_tool(self):
        cqy_file = "Query_Baseline_08Sept14.cqy"
        random_number = random.randint(1000, 9999)
        cqy_file_name_updated = f"Query_Baseline_08Sept14_{random_number}.cqy"
        home_page = HomePage(self.page)
        # Click on Server Files and Folder
        home_page.select_pane(home_page.SERVER_FILES_AND_FOLDERS)
        # Expand files section
        home_page.expand_files_section()
        # Click on provided 'baseline1' folder
        home_page.open_folder(self.BASELINE_FOLDER_NAME)
        # Close all open tabs
        home_page.close_all_open_tabs()
        # Open 'Query_Baseline_08Sept14.cqy' file
        home_page.open_file(cqy_file)

        # Validate the existing filter applied to the CQY file
        home_page.validate_existing_filter()

        # Run the CQY file with the existing filter
        home_page.run_cqy_file()

        # Add a new filter to the CQY file
        home_page.add_new_filter()

        # Run the CQY file with the newly added filter
        home_page.run_cqy_file()

        # Validate the results generated after applying the new filter
        home_page.validate_results_per_new_filter()

        # Save the CQY file with the updated filter under a new name
        home_page.save_as_cqy_file(self.BASELINE_FOLDER_NAME, cqy_file_name_updated)

        # Close all open tabs
        home_page.close_all_open_tabs()

        # Reopen the updated CQY file
        home_page.open_file(cqy_file_name_updated)

        # Validate the updated filter applied to the CQY file
        home_page.validate_updated_cqy_filter()



