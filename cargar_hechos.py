import pandas as pd
import pyodbc

# 1. Conexión a SQL Server LocalDB
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=(localdb)\\MSSQLLocalDB;"
    "DATABASE=DW_Superstore;"
    "Trusted_Connection=yes;"
)
cursor = conn.cursor()
print("✅ Conectado a DW_Superstore")

# 2. Cargar CSV de hechos (ventas)
df_fact = pd.read_csv("C:/CSV/Fact_Ventas.csv", sep=';', encoding='utf-8', on_bad_lines='skip')
df_fact.columns = df_fact.columns.str.strip()
print("📦 CSV de hechos cargado:", df_fact.shape[0], "filas")

# 3. Cargar tabla DIM_Region desde la base de datos
query_region = "SELECT RegionID, Country, State, City, PostalCode, Region FROM DIM_Region"
df_region = pd.read_sql(query_region, conn)
print("📍 Regiones cargadas desde DIM_Region:", df_region.shape[0])

# 🧹 Asegurar que todas las columnas de unión sean texto
for col in ["PostalCode", "Country", "State", "City", "Region"]:
    if col in df_fact.columns:
        df_fact[col] = df_fact[col].astype(str).str.strip()
    if col in df_region.columns:
        df_region[col] = df_region[col].astype(str).str.strip()

# 4. Hacer el merge entre df_fact y df_region por columnas de localización
df_merged = pd.merge(
    df_fact,
    df_region,
    on=["Country", "State", "City", "PostalCode", "Region"],
    how="left"
)

# 5. Insertar fila por fila en FACT_Ventas, ignorando errores
insertados = 0
omitidos = 0
for _, row in df_merged.iterrows():
    try:
        cursor.execute("""
            INSERT INTO FACT_Ventas (
                RowID, OrderID, DateID, ProductID, CustomerID, RegionID, 
                Sales, Quantity, Discount, Profit
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, 
            int(row["RowID"]),
            row["OrderID"],
            int(row["DateID"]),
            row["ProductID"],
            row["CustomerID"],
            int(row["RegionID"]),
            float(row["Sales"]),
            int(row["Quantity"]),
            float(row["Discount"]),
            float(row["Profit"])
        )
        insertados += 1
    except Exception as e:
        omitidos += 1
        print(f"⚠️ Fila omitida RowID={row.get('RowID', 'N/A')} -> {e}")

conn.commit()
conn.close()

print(f"🎉 Carga completada: {insertados} filas insertadas.")
if omitidos > 0:
    print(f"⚠️ {omitidos} filas fueron omitidas debido a errores.")
