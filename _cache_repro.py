import streamlit as st
from styleos.engine.catalog import load_catalog
from styleos.engine.outfit import generate_all

@st.cache_data(show_spinner=False)
def _generate(_catalog):
    return generate_all(_catalog)

cat = load_catalog('styleos_external_catalog_200_products.csv', source_name='ext')
st.write("loaded", len(cat))
try:
    outs = _generate(cat)
    st.write("cached generate ->", len(outs), "outfits")
except Exception as e:
    import traceback
    st.write("ERROR:", repr(e))
    st.text(traceback.format_exc())
