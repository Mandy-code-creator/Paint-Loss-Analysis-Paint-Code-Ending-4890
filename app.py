import streamlit as st
import pandas as pd

# Set the main title of the app
st.title("Paint Yield Analysis - Dimension Variance (*4890)")

# Create two columns for file uploads
col1, col2 = st.columns(2)
with col1:
    file_gi = st.file_uploader("Upload Galvanizing Line (GI) File", type=['csv', 'xlsx'])
with col2:
    file_ccl = st.file_uploader("Upload Color Coating Line (CCL) File", type=['csv', 'xlsx'])

if file_gi is not None and file_ccl is not None:
    # Read files based on their extension
    df_gi = pd.read_excel(file_gi) if file_gi.name.endswith('.xlsx') else pd.read_csv(file_gi)
    df_ccl = pd.read_excel(file_ccl) if file_ccl.name.endswith('.xlsx') else pd.read_csv(file_ccl)
    
    st.write("Data loaded successfully! Processing...")
    
    # Define your actual column names here (update these to match your files)
    coil_col = "Coil_ID" 
    paint_col = "Paint_Code"
    width_col = "Width"
    length_col = "Length"
    
    try:
        # Convert paint code column to string to avoid type errors during string operations
        df_ccl[paint_col] = df_ccl[paint_col].astype(str)
        
        # Filter CCL data for paint codes ending with '4890'
        df_ccl_filtered = df_ccl[df_ccl[paint_col].str.endswith('4890', na=False)]
        
        st.info(f"Found {len(df_ccl_filtered)} coils with paint code ending in '4890' in the CCL data.")
        
        if not df_ccl_filtered.empty:
            # Merge filtered CCL data with GI data using an inner join
            df_merged = pd.merge(
                df_ccl_filtered, 
                df_gi, 
                on=coil_col, 
                how='inner', 
                suffixes=('_CCL', '_GI')
            )
            
            # Calculate the difference in dimensions (CCL - GI)
            df_merged['Delta_Width'] = df_merged[f'{width_col}_CCL'] - df_merged[f'{width_col}_GI']
            df_merged['Delta_Length'] = df_merged[f'{length_col}_CCL'] - df_merged[f'{length_col}_GI']
            
            st.success(f"Successfully merged {len(df_merged)} coils with GI data!")
            
            # Select specific columns to display for clarity
            display_cols = [
                coil_col, paint_col, 
                f'{width_col}_GI', f'{width_col}_CCL', 'Delta_Width', 
                f'{length_col}_GI', f'{length_col}_CCL', 'Delta_Length'
            ]
            st.dataframe(df_merged[display_cols].head(15))
            
        else:
            st.warning("No data matches the paint code 4890 in the CCL file.")
            
    except KeyError as e:
        st.error(f"Error: Column {e} not found in the dataset. Please check your column names!")
