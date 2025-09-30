import pandas as pd
import pyodbc

# 1️⃣ Conexión a SQL Server LocalDB
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=(localdb)\\MSSQLLocalDB;"
    "DATABASE=DW_Superstore;"
    "Trusted_Connection=yes;"
)
cursor = conn.cursor()
print("✅ Conectado a DW_Superstore")

# ==========================================
# 🕒 CARGAR DIM_Tiempo
# ==========================================
df_tiempo = pd.read_csv("C:/CSV/Dim_Tiempo.csv", sep=';')
df_tiempo.columns = df_tiempo.columns.str.strip()
df_tiempo.rename(columns={"Order Date": "OrderDate"}, inplace=True)
df_tiempo['OrderDate'] = pd.to_datetime(df_tiempo['OrderDate'], format='%d/%m/%Y', errors='coerce')

# Revisar fechas inválidas
if df_tiempo['OrderDate'].isnull().any():
    print("⚠️ Atención: Hay filas con fechas inválidas. Revísalas:")
    print(df_tiempo[df_tiempo['OrderDate'].isnull()])

print("\n📦 Cargando DIM_Tiempo...")
for _, row in df_tiempo.iterrows():
    cursor.execute("""
        INSERT INTO DIM_Tiempo (DateID, OrderDate, Year, Quarter, Month, MonthName, Day)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, 
        int(row['DateID']),
        row['OrderDate'],
        int(row['Year']),
        int(row['Quarter']),
        int(row['Month']),
        row['MonthName'],
        int(row['Day'])
    )
print(f"✅ {len(df_tiempo)} fechas insertadas.")

# ==========================================
# 🛍️ CARGAR DIM_Producto
# ==========================================
df_producto = pd.read_csv("C:/CSV/Dim_Producto.csv", sep=';')
df_producto.columns = df_producto.columns.str.strip()

print("\n📦 Cargando DIM_Producto...")
for _, row in df_producto.iterrows():
    cursor.execute("""
        INSERT INTO DIM_Producto (ProductID, ProductName, Category, SubCategory)
        VALUES (?, ?, ?, ?)
    """,
        row['Product ID'],
        row['Product Name'],
        row['Category'],
        row['Sub-Category']
    )
print(f"✅ {len(df_producto)} productos insertados.")

# ==========================================
# 👤 CARGAR DIM_Cliente
# ==========================================
df_cliente = pd.read_csv("C:/CSV/Dim_Clientes.csv", sep=';')
df_cliente.columns = df_cliente.columns.str.strip()

print("\n👤 Cargando DIM_Cliente...")
for _, row in df_cliente.iterrows():
    cursor.execute("""
        INSERT INTO DIM_Cliente (CustomerID, CustomerName, Segment)
        VALUES (?, ?, ?)
    """,
        row['Customer ID'],
        row['Customer Name'],
        row['Segment']
    )
print(f"✅ {len(df_cliente)} clientes insertados.")

# ==========================================
# 🌎 CARGAR DIM_Region
# ==========================================
df_region = pd.read_csv("C:/CSV/Dim_Region.csv", sep=';')
df_region.columns = df_region.columns.str.strip()
df_region = df_region.drop_duplicates()  # Eliminar duplicados completos

print("\n🌎 Cargando DIM_Region (sin duplicados)...")
for _, row in df_region.iterrows():
    cursor.execute("""
        INSERT INTO DIM_Region (Country, City, State, PostalCode, Region)
        VALUES (?, ?, ?, ?, ?)
    """,
        row['Country'],
        row['City'],
        row['State'],
        row['Postal Code'],
        row['Region']
    )
print(f"✅ {len(df_region)} regiones únicas insertadas.")

# ==========================================
# ✅ Confirmar y cerrar conexión
# ==========================================
conn.commit()
conn.close()
print("\n🎉 Todas las dimensiones cargadas correctamente en DW_Superstore.")
