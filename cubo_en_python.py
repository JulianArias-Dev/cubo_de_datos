import pandas as pd
import pyodbc

# Conexión a SQL Server
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=(localdb)\\MSSQLLocalDB;"
    "DATABASE=DW_Superstore;"
    "Trusted_Connection=yes;"
)

# Leer hechos
df_fact = pd.read_sql("SELECT * FROM FACT_Ventas", conn)
df_dim_tiempo = pd.read_sql("SELECT * FROM DIM_Tiempo", conn)
df_dim_producto = pd.read_sql("SELECT * FROM DIM_Producto", conn)
df_dim_cliente = pd.read_sql("SELECT * FROM DIM_Cliente", conn)
df_dim_region = pd.read_sql("SELECT * FROM DIM_Region", conn)

# Merge de dimensiones
df = df_fact.merge(df_dim_tiempo, on="DateID") \
            .merge(df_dim_producto, on="ProductID") \
            .merge(df_dim_cliente, on="CustomerID") \
            .merge(df_dim_region, on="RegionID")

# Pivot: total de ventas por Region y Categoria de Producto
cubo = pd.pivot_table(
    df,
    values="Sales",
    index=["Region"],       # fila = dimensión
    columns=["Category"],   # columna = dimensión
    aggfunc="sum",          # medida
    fill_value=0
)

print(cubo)
