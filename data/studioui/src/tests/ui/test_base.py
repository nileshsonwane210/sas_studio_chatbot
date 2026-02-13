import pytest


@pytest.mark.usefixtures("setup")
class TestBase:
    BASELINE_FOLDER_NAME = "baseline1"
    LAX_BASELINE_DIR_PATH = "/install/users/sasdemo/" + BASELINE_FOLDER_NAME
    pass