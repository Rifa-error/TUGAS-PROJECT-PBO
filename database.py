import mysql.connector

class Database:

    def __init__(self):

        self.__host = "localhost"
        self.__user = "root"
        self.__password = ""
        self.__database = "smartkos"

    def get_connection(self):

        return mysql.connector.connect(
            host=self.__host,
            user=self.__user,
            password=self.__password,
            database=self.__database
        )