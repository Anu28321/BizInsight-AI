
import streamlit as st
import pandas as pd
from io import BytesIO

st.title("📂 Data Upload & Cleaning")
st.write("Upload, inspect and clean your business dataset.")

uploaded_file = st.file_uploader(
    "Upload CSV or Excel file",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    try:
        # Read uploaded file
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        st.success("Dataset uploaded successfully!")

        st.subheader("1. Original Dataset")
        st.write("Rows:", len(df))
        st.write("Columns:", len(df.columns))
        st.dataframe(df.head(10), use_container_width=True)

        # Data quality report
        st.subheader("2. Data Quality Report")

        missing_values = df.isnull().sum()
        duplicate_count = int(df.duplicated().sum())

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Rows", len(df))
        col2.metric("Missing Values", int(missing_values.sum()))
        col3.metric("Duplicate Rows", duplicate_count)

        quality_report = pd.DataFrame({
            "Column": df.columns,
            "Missing Values": missing_values.values,
            "Data Type": df.dtypes.astype(str).values
        })

        st.dataframe(quality_report, use_container_width=True)

        # Cleaning options
        st.subheader("3. Clean Dataset")

        remove_duplicates = st.checkbox(
            "Remove duplicate rows",
            value=True
        )

        fill_missing = st.checkbox(
            "Fill missing values",
            value=True
        )

        if st.button("🧹 Clean Dataset"):

            cleaned_df = df.copy()

            if remove_duplicates:
                cleaned_df = cleaned_df.drop_duplicates()

            if fill_missing:
                for column in cleaned_df.columns:

                    if pd.api.types.is_numeric_dtype(cleaned_df[column]):
                        median_value = cleaned_df[column].median()

                        if pd.notna(median_value):
                            cleaned_df[column] = cleaned_df[column].fillna(
                                median_value
                            )
                    else:
                        if cleaned_df[column].notna().any():
                            mode_value = cleaned_df[column].mode().iloc[0]
                            cleaned_df[column] = cleaned_df[column].fillna(
                                mode_value
                            )

            st.session_state.business_df = cleaned_df
            st.session_state.cleaned_df = cleaned_df

            st.success("Dataset cleaned and saved for other pages!")

            st.subheader("4. Cleaned Dataset")
            st.write("Remaining Rows:", len(cleaned_df))
            st.write(
                "Remaining Missing Values:",
                int(cleaned_df.isnull().sum().sum())
            )

            st.dataframe(cleaned_df, use_container_width=True)

            csv_data = cleaned_df.to_csv(index=False).encode("utf-8")

            st.download_button(
                "📥 Download Cleaned CSV",
                data=csv_data,
                file_name="cleaned_business_data.csv",
                mime="text/csv"
            )

    except Exception as error:
        st.error(f"Unable to process the uploaded file: {error}")

else:
    st.info("Upload a CSV or Excel file to get started.")
