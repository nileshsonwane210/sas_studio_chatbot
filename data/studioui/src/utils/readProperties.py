import configparser
import os
from playui.util.loggerUtils import Log

config = configparser.RawConfigParser()
config.read("C:/views/sas9/ui_studioui/studioui/src/configurations/config.ini")


class ReadConfig:
    @staticmethod
    def get_url():

        if bool(os.getenv("SAS_BASE_URL") and os.getenv("APPLICATION_ID")):
            Log.loggen().info(
                "got sas base url and application id from environment" + os.getenv("SAS_BASE_URL") + os.getenv(
                    "APPLICATION_ID"))
            url = os.getenv("SAS_BASE_URL") + os.getenv("APPLICATION_ID")
        elif bool(os.getenv("SAS_BASE_URL")):
            Log.loggen().info("got only sas base url  " + os.getenv("SAS_BASE_URL"))
            url = os.getenv("SAS_BASE_URL") + config.get('app info', 'APPLICATION_ID')
        else:
            Log.loggen().info("did not found sas base url and application getting from config")
            url = config.get('app info', 'SAS_BASE_URL') + config.get('app info', 'APPLICATION_ID')
        return url

    @staticmethod
    def get_username():
        if bool(os.getenv("SAS_TEST_USER")):
            username = os.getenv("SAS_TEST_USER")
        else:
            username = config.get('app info', 'SAS_TEST_USER')
        return username

    @staticmethod
    def get_password():
        if bool(os.getenv("SAS_TEST_PASSWORD")):
            password = os.getenv("SAS_TEST_PASSWORD")
        else:
            password = config.get('app info', 'SAS_TEST_PASSWORD')
        return password

    @staticmethod
    def get_admin_username():
        if bool(os.getenv("SAS_ADMIN_USER")):
            username = os.getenv("SAS_ADMIN_USER")
        else:
            username = config.get('app info', 'SAS_ADMIN_USER')
        return username

    @staticmethod
    def get_admin_password():
        if bool(os.getenv("SAS_ADMIN_PASSWORD")):
            password = os.getenv("SAS_ADMIN_PASSWORD")
        else:
            password = config.get('app info', 'SAS_ADMIN_PASSWORD')
        return password

    @staticmethod
    def get_adminState():
        admin = config.get('app info', 'ADMIN')
        return admin

    @staticmethod
    def get_property(key):
        if bool(os.getenv(key)):
            value = os.getenv(key)
        else:
            value = config.get('app info', key)
        return value

    @staticmethod
    def get_database_username():
        if bool(os.getenv("DATABASE_USERNAME")):
            DATABASE_USERNAME = os.getenv("DATABASE_USERNAME")
        else:
            DATABASE_USERNAME = config.get('database info', 'DATABASE_USERNAME')
        return DATABASE_USERNAME

    @staticmethod
    def get_database_password():
        if bool(os.getenv("DATABASE_PASSWORD")):
            DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD")
        else:
            DATABASE_PASSWORD = config.get('database info', 'DATABASE_PASSWORD')
        return DATABASE_PASSWORD

    @staticmethod
    def get_database_host():
        if bool(os.getenv("DATABASE_HOST")):
            DATABASE_HOST = os.getenv("DATABASE_HOST")
        else:
            DATABASE_HOST = config.get('database info', 'DATABASE_HOST')
        return DATABASE_HOST

    @staticmethod
    def get_database_port():
        if bool(os.getenv("DATABASE_PORT")):
            DATABASE_PORT = os.getenv("DATABASE_PORT")
        else:
            DATABASE_PORT = config.get('database info', 'DATABASE_PORT')
        return DATABASE_PORT

    @staticmethod
    def get_database_name():
        if bool(os.getenv("DATABASE_NAME")):
            DATABASE_NAME = os.getenv("DATABASE_NAME")
        else:
            DATABASE_NAME = config.get('database info', 'DATABASE_NAME')
        return DATABASE_NAME

    @staticmethod
    def get_email_receiver():
        if bool(os.getenv("EMAIL_RECEIVER")):
            email_receiver = os.getenv("EMAIL_RECEIVER")
        else:
            email_receiver = config.get('email info', 'EMAIL_RECEIVER')
        return email_receiver

    @staticmethod
    def get_base_url():
        if bool(os.getenv("SAS_BASE_URL")):
            url = os.getenv("SAS_BASE_URL")
        else:
            url = config.get('app info', 'SAS_BASE_URL')
        return url

    @staticmethod
    def get_api_username():
        username = config.get('api info', 'USERNAME')
        return username

    @staticmethod
    def get_api_password():
        password = config.get('api info', 'PASSWORD')
        return password

    @staticmethod
    def get_proxy():
        if bool(os.getenv("BROWSER_PROXY")):
            browser_proxy = os.getenv("BROWSER_PROXY")
        else:
            browser_proxy = config.get('app info', 'BROWSER_PROXY')
        return browser_proxy

    @staticmethod
    def get_proxy_port():
        if bool(os.getenv("BROWSER_PROXY_PORT")):
            browser_proxy_port = os.getenv("BROWSER_PROXY_PORT")
        else:
            browser_proxy_port = config.get('app info', 'BROWSER_PROXY')
        return browser_proxy_port
