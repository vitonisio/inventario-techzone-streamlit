# examen2
import streamlit as st
import pandas as pd
import numpy as np
import datetime
import os
import matplotlib.pyplot as plt

st.set_page_config(page_title="Gestión de Inventario TechZone", layout="wide")
st.title("Sistema de Gestión y Análisis Inteligente de Inventario - TechZone S.R.L.")

# ----------------------------
# Carga automática del Excel
# ----------------------------
file_path = "InventarioTechZone.xlsx"  # debe estar en la misma carpeta que este script

if os.path.exists(file_path):
    df = pd.read_excel(file_path)
    df.columns = df.columns.str.strip()  # limpiar nombres de columnas
else:
    st.error(f"⚠️ El archivo '{file_path}' no se encontró. Por favor verifica la ruta.")
    st.stop()

# Conversión de fecha

df['FechaIngreso'] = pd.to_datetime(df['FechaIngreso'], errors='coerce')

st.subheader("Inventario completo")
st.dataframe(df)


# Filtros interactivos

st.sidebar.header("Filtros de inventario")

# Filtro por categoría
categorias = df['Categoria'].unique().tolist()
categorias_seleccionadas = st.sidebar.multiselect("Filtrar por categoría", categorias, default=categorias)
df_filtrado = df[df['Categoria'].isin(categorias_seleccionadas)]

# Filtro por estado
estados = ["Disponible", "Agotado", "Descontinuado", "Crítico"]
estados_seleccionados = st.sidebar.multiselect("Filtrar por estado", estados, default=estados)
df_filtrado = df_filtrado[df_filtrado['Estado'].isin(estados_seleccionados)]

# Filtro por rango de precios
min_precio = float(df_filtrado['Precio'].min())
max_precio = float(df_filtrado['Precio'].max())
precio_rango = st.sidebar.slider("Filtrar por rango de precio", min_value=min_precio, max_value=max_precio,
                                  value=(min_precio, max_precio))
df_filtrado = df_filtrado[(df_filtrado['Precio'] >= precio_rango[0]) & (df_filtrado['Precio'] <= precio_rango[1])]

# Filtro por palabra clave en el nombre del producto
busqueda = st.sidebar.text_input("Buscar por nombre o palabra clave")
if busqueda:
    df_filtrado = df_filtrado[df_filtrado['Producto'].str.contains(busqueda, case=False, na=False)]

# Filtro por stock mínimo
activar_stock = st.sidebar.checkbox("Filtrar por stock mínimo")
if activar_stock:
    stock_min = st.sidebar.number_input("Stock mínimo", min_value=0, value=1)
    df_filtrado = df_filtrado[df_filtrado['Stock'] >= stock_min]

st.subheader("Inventario filtrado")
st.dataframe(df_filtrado)


# Formulario de registro de nuevos productos

st.subheader("Registrar nuevo producto")
with st.form("registro_producto", clear_on_submit=True):
    nombre = st.text_input("Nombre del producto")
    categoria = st.selectbox("Categoría", ["Laptop", "Monitor", "Accesorio", "Periférico", "Componente"])
    precio = st.number_input("Precio unitario", min_value=0.01, step=0.01)
    stock = st.number_input("Stock disponible", min_value=0, step=1)
    fecha_ingreso = st.date_input("Fecha de ingreso", value=datetime.date.today())
    descontinuado = st.checkbox("Descontinuado")
    submitted = st.form_submit_button("Registrar producto")

    if submitted:
        errores = []
        if not nombre:
            errores.append("El nombre no puede estar vacío.")
        if precio <= 0:
            errores.append("El precio debe ser mayor que 0.")
        if stock < 0:
            errores.append("El stock no puede ser negativo.")
        if fecha_ingreso > datetime.date.today():
            errores.append("La fecha de ingreso no puede ser futura.")

        if errores:
            for e in errores:
                st.error(e)
        else:
            # Generar código único
            codigo = f"P{np.random.randint(1000,9999)}"
            # Determinar estado automáticamente
            if descontinuado:
                estado = "Descontinuado"
            elif stock == 0:
                estado = "Agotado"
            elif stock < 5:
                estado = "Crítico"
            else:
                estado = "Disponible"

            nuevo_producto = {
                "Codigo": codigo,
                "Producto": nombre,
                "Categoria": categoria,
                "Precio": precio,
                "Stock": stock,
                "FechaIngreso": pd.to_datetime(fecha_ingreso),
                "Estado": estado
            }
            df = pd.concat([df, pd.DataFrame([nuevo_producto])], ignore_index=True)
            df_filtrado = pd.concat([df_filtrado, pd.DataFrame([nuevo_producto])], ignore_index=True)
            st.success(f"Producto '{nombre}' registrado exitosamente con código {codigo}.")


# Cálculos dinámicos

df_filtrado['ValorTotal'] = df_filtrado['Precio'] * df_filtrado['Stock']
df_filtrado['MargenGanancia'] = df_filtrado['Precio'] * 0.12
df_filtrado['DiasEnInventario'] = (pd.Timestamp.today() - df_filtrado['FechaIngreso']).dt.days

st.subheader("Inventario con métricas")
st.dataframe(df_filtrado)


# Gráficos

st.subheader("Visualización de inventario")
fig, axes = plt.subplots(1, 2, figsize=(14,5))

# Cantidad de productos por categoría
df_filtrado.groupby('Categoria')['Producto'].count().plot(kind='bar', ax=axes[0], color='skyblue')
axes[0].set_title("Cantidad de productos por categoría")
axes[0].set_ylabel("Cantidad")

# Valor total por categoría
df_filtrado.groupby('Categoria')['ValorTotal'].sum().plot(kind='pie', ax=axes[1], autopct='%1.1f%%')
axes[1].set_ylabel("")
axes[1].set_title("Valor total por categoría")

st.pyplot(fig)

# TOP 5 productos más valiosos
top5 = df_filtrado.sort_values('ValorTotal', ascending=False).head(5)
st.subheader("TOP 5 productos más valiosos")
fig2, ax2 = plt.subplots(figsize=(8,5))
ax2.bar(top5['Producto'], top5['ValorTotal'], color='orange')
ax2.set_ylabel("Valor Total")
ax2.set_title("TOP 5 productos por ValorTotal")
plt.xticks(rotation=45)
st.pyplot(fig2)