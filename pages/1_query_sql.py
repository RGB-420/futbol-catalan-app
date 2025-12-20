import streamlit as st
from utils.query_runner import run_query
from utils.schema import get_tables, get_columns

st.header("SQL Query Tool")

st.subheader("Esquema de la base de datos")

tables = get_tables()
table = st.selectbox("Tablas disponibles", tables)

columns_df = get_columns(table)
st.dataframe(columns_df.reset_index(drop=True))

query = st.text_area(
    "Escribe tu consulta SQL",
    height=200,
    placeholder="SELECT * FROM tabla LIMIT 10;"
)

run = st.button("▶ Ejecutar")

if run:
    if not query.strip().lower().startswith("select"):
        st.error("Solo se permiten consultas SELECT")
    else:
        df, error = run_query(query)

        if error:
            st.error(error)
        else:
            st.success(f"{len(df)} filas devueltas")
            st.dataframe(df.reset_index(drop=True))