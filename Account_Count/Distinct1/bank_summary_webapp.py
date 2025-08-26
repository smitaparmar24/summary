import pandas as pd
import streamlit as st
import io

st.set_page_config(
    page_title="Account-wise Summary Uploader", layout="centered")
st.title("🏦 Account-wise Transaction & Disputed Amount Summary")
st.markdown(
    "Upload **1 to 15 Excel files** and then click **Process Files** to generate the summary."
)

uploaded_files = st.file_uploader(
    "Choose Excel files",
    type=["xlsx", "xls"],
    accept_multiple_files=True
)
process_files = st.button("Process Files")

if uploaded_files:
    st.write(f"{len(uploaded_files)} file(s) uploaded:")
    for f in uploaded_files:
        st.write(f"• {f.name} — {f.size} bytes")

    if process_files:
        if not (1 <= len(uploaded_files) <= 15):
            st.warning("Please upload between 1 to 15 Excel files.")
        else:
            all_data = []

            for uploaded_file in uploaded_files:
                st.write(f"Reading file: {uploaded_file.name} ...")
                try:
                    df = pd.read_excel(uploaded_file)

                    
                    df.columns = [
                        str(col).strip().lower() if col is not None else ""
                        for col in df.columns
                    ]

                    
                    columns_map = {}
                    for col in df.columns:
                        if 'acknowledgement' in col and 'no' in col:
                            columns_map['acknowledgement no.'] = col
                        elif 'account' in col and 'no' in col:
                            columns_map['account no.'] = col
                        elif 'transaction' in col and 'amount' in col:
                            columns_map['transaction amount'] = col
                        elif 'disputed' in col and 'amount' in col:
                            columns_map['disputed amount'] = col
                        elif 'bank' in col or 'fi' in col:
                            columns_map['bank name'] = col
                        elif 'ifsc' in col:  
                            columns_map['ifsc code'] = col

                    
                    required = {'acknowledgement no.',
                                'transaction amount', 'account no.'}
                    if not required.issubset(columns_map):
                        st.warning(
                            f"Missing required columns in {uploaded_file.name}. Columns detected: {list(columns_map.keys())}. Skipping."
                        )
                        continue

                    
                    data = df[[columns_map['account no.'],
                               columns_map['acknowledgement no.'],
                               columns_map['transaction amount']]]
                    data.columns = ['account no.',
                                    'acknowledgement no.', 'transaction amount']

                    
                    data['bank name'] = df[columns_map['bank name']
                                           ] if 'bank name' in columns_map else 'Unknown'

                    
                    if 'ifsc code' in columns_map:
                        data['ifsc code'] = df[columns_map['ifsc code']].astype(
                            str).str.strip()
                    else:
                        data['ifsc code'] = 'Unknown'

                    
                    data['disputed amount'] = df[columns_map['disputed amount']
                                                 ] if 'disputed amount' in columns_map else 0

                    
                    data['transaction amount'] = pd.to_numeric(
                        data['transaction amount'], errors='coerce')
                    data['disputed amount'] = pd.to_numeric(
                        data['disputed amount'], errors='coerce')

                    
                    data = data.dropna(subset=['transaction amount'])

                    st.write(
                        f"{uploaded_file.name} processed successfully: {len(data)} valid rows.")
                    all_data.append(data)

                except Exception as e:
                    st.error(f"Error processing {uploaded_file.name}: {e}")

            
            if all_data:
                combined_df = pd.concat(all_data, ignore_index=True)

                
                summary = combined_df.groupby(['account no.', 'bank name', 'ifsc code']).agg({
                    'acknowledgement no.': pd.Series.nunique,
                    'transaction amount': 'sum',
                    'disputed amount': 'sum'
                }).reset_index()

                
                summary.columns = [
                    'Account No.',
                    'Bank Name',
                    'IFSC Code',
                    'Distinct Ack No. Count',
                    'Total Transaction Amount',
                    'Total Disputed Amount'
                ]

                
                summary['Total Transaction Amount'] = summary['Total Transaction Amount'].map(
                    '{:,.2f}'.format)
                summary['Total Disputed Amount'] = summary['Total Disputed Amount'].map(
                    '{:,.2f}'.format)

                st.success("Summary generated:")
                st.dataframe(summary, use_container_width=True)

                
                buffer = io.BytesIO()
                MAX_ROWS = 1_048_576
                MAX_DATA_ROWS = MAX_ROWS - 1

                with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                    if not summary.empty:
                        if len(summary) > MAX_DATA_ROWS:
                            st.warning(
                                "⚠️ Summary too large for a single Excel sheet. Splitting into multiple sheets...")
                            for i in range(0, len(summary), MAX_DATA_ROWS):
                                chunk = summary.iloc[i:i + MAX_DATA_ROWS]
                                chunk.to_excel(
                                    writer, sheet_name=f"Summary_Part_{(i // MAX_DATA_ROWS) + 1}", index=False)
                        else:
                            summary.to_excel(
                                writer, sheet_name="Summary", index=False)
                    else:
                        pd.DataFrame({"Message": ["No valid data to summarize"]}).to_excel(
                            writer, sheet_name="Info", index=False
                        )

                buffer.seek(0)

                st.download_button(
                    label="📥 Download Summary as Excel",
                    data=buffer,
                    file_name="bank_summary.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

                
                csv_data = summary.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📄 Download Summary as CSV",
                    data=csv_data,
                    file_name="bank_summary.csv",
                    mime="text/csv"
                )

            else:
                st.error("No valid data found in uploaded files.")
else:
    st.info("Please upload 1 to 15 Excel files and then click **Process Files**.")
