import pandas as pd
import streamlit as st
import io

# Page settings
st.set_page_config(page_title="Bank Summary Uploader", layout="centered")
st.title("🏦 Bank Transfer Summary Generator")
st.markdown("Upload **1 to 3 Excel files** and then click **Process Files** to generate the summary.")


uploaded_files = st.file_uploader("Choose Excel files", type=["xlsx", "xls"], accept_multiple_files=True)

process_files = st.button("Process Files")

if uploaded_files:
    st.write(f" {len(uploaded_files)} file(s) uploaded:")
    for f in uploaded_files:
        st.write(f"• {f.name} — {f.size} bytes")

    if process_files:
        if not (1 <= len(uploaded_files) <= 3):
            st.warning(" Please upload between 1 to 3 Excel files.")
        else:
            all_data = []
            for uploaded_file in uploaded_files:
                st.write(f" Reading file: {uploaded_file.name} ...")
                try:
                    df = pd.read_excel(uploaded_file)
                    
                    
                    df.columns = [col.strip().lower() for col in df.columns]

                    columns_map = {}
                    for col in df.columns:
                        if ('bank' in col and 'from' in col) or ('money' in col and 'bank' in col):
                            columns_map['bank name'] = col
                        elif 'ack' in col and 'no' in col:
                            columns_map['acknowledgement no.'] = col
                        elif 'amount' in col:
                            columns_map['amount'] = col
                        elif 'account' in col and 'no' in col:
                            columns_map['account no.'] = col

                    required = {'bank name', 'acknowledgement no.', 'amount', 'account no.'}
                    if not required.issubset(columns_map):
                        st.warning(f" Missing required columns in {uploaded_file.name}. Columns detected: {list(columns_map.keys())}. Skipping.")
                        continue

                    data = df[[columns_map['bank name'], columns_map['acknowledgement no.'],
                               columns_map['amount'], columns_map['account no.']]]
                    data.columns = ['bank name', 'acknowledgement no.', 'amount', 'account no.']
                    data['amount'] = pd.to_numeric(data['amount'], errors='coerce')
                    data = data.dropna(subset=['amount'])

                    st.write(f" {uploaded_file.name} processed successfully: {len(data)} valid rows.")
                    all_data.append(data)
                except Exception as e:
                    st.error(f" Error processing {uploaded_file.name}: {e}")

            if all_data:
                combined_df = pd.concat(all_data, ignore_index=True)

                summary = combined_df.groupby('bank name').agg({
                    'acknowledgement no.': pd.Series.nunique,
                    'account no.': pd.Series.nunique,
                    'amount': 'sum'
                }).reset_index()
                summary.columns = ['Bank Name', 'Distinct Ack No. Count', 'Distinct Account No. Count', 'Total Amount']
                summary['Total Amount'] = summary['Total Amount'].map('{:,.2f}'.format)

                st.success(" Summary generated:")
                st.dataframe(summary)

                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                    summary.to_excel(writer, sheet_name="Sheet1", index=False)

                st.download_button(
                    label=" Download Summary Excel",
                    data=buffer.getvalue(),
                    file_name="bank_summary.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            else:
                st.error(" No valid data found in uploaded files.")
else:
    st.info(" Please upload 1 to 3 Excel files and then click **Process Files**.")
