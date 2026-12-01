import os
import pymysql

def get_db():
    return pymysql.connect(
        host="localhost",
        user="petmatch",
        password=os.environ.get("DB_PASSWORD", "petmatch_dev"),
        database="PetMatchDB",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )
