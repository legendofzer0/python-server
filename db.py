import pyodbc

def get_connection():
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=DESKTOP-V659LRI\\SQLEXPRESS;"
        "DATABASE=FitnessDb;"
        "Trusted_Connection=yes;"
    )
    return conn
