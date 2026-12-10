import pyodbc

CONEXION = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=plomeros_db;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

def obtener_conexion():
    return pyodbc.connect(CONEXION)