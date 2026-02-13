import psycopg2
import subprocess
import os
from playui.util.readProperties import ReadConfig

DATABASE_HOST = ReadConfig.get_database_host()
DATABASE_PASSWORD = ReadConfig.get_database_password()
DATABASE_USERNAME = ReadConfig.get_database_username()
DATABASE_PORT = ReadConfig.get_database_port()
DATABASE_NAME = ReadConfig.get_database_name()
SQL_FILE = os.getenv('SQL_FILE')


def connectPG():
    keepalive_kwargs = {
        "keepalives": 1,
        "keepalives_idle": 60,
        "keepalives_interval": 10,
        "keepalives_count": 5
    }
    try:
        conn = psycopg2.connect(host=DATABASE_HOST, port=DATABASE_PORT, database=DATABASE_NAME,
                                user=DATABASE_USERNAME, password=DATABASE_PASSWORD, **keepalive_kwargs)
        conn.autocommit = True
        print('Postgres Databse connected successfully')
        return conn
    except (Exception, psycopg2.DatabaseError) as error:
        print('Unable to access Postgres Database. Error :- ', error)
        return False


def verify_data_load():  # for other products and log failures product wise
    conn = None
    conn = connectPG()
    assert conn, "Access to Postgres Failed "
    isLoadRequired = False
    row_count = 0
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT EXISTS ( SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA ='planning' and TABLE_NAME ='sale')")
        isTableExists = cur.fetchall()[0][0]
        if isTableExists == True:
            print('Data load verfication: Table schema and table name exists in database')
            cur.execute("SELECT count(*) FROM planning.sale")
            row_count = cur.fetchall()[0][0]
            if row_count > 0:
                print('Data load verfication: Row count for table is:', row_count)
                isLoadRequired = False
            else:
                print('Table row count is 0: Data Load process is required')
                isLoadRequired = True
        else:
            print('Table schema does not exist: Data Load is required')
            isLoadRequired = True
    except Exception as err:
        print('Data load verfication Failed: SQL queries failed : ', err)
        isLoadRequired = True
    cur.close()
    conn.close()
    return isLoadRequired



def fetch_single_record(sql_query):
    conn = connectPG()
    assert conn, "Access to Postgres Failed "
    cur = conn.cursor()
    try:
        cur.execute(sql_query)
        value  = (cur.fetchall()[0][0])
    except Exception as err:
        print("table is not present in database")
        
    cur.close()
    conn.close()
    return value
        