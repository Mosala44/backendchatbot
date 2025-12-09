from pymongo import MongoClient

# Conexión al servidor MongoDB local
client = MongoClient("mongodb://localhost:27017/")

# Seleccionar la base de datos
db = client["proyecto"]

# Seleccionar colecciones
camiones_col = db["camion"]
datos_col = db["datos"]