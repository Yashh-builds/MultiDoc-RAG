
import pandas as pd


def extract_excel(file_path):
    """
    Extract data from all sheets in an Excel workbook.
    """

    extracted_data = []

    excel_file = pd.ExcelFile(file_path)

    for sheet_name in excel_file.sheet_names:

        dataframe = pd.read_excel(
            excel_file,
            sheet_name=sheet_name
        )

        text = dataframe.to_string(index=False)

        if text.strip():
            extracted_data.append({
                "text": text,
                "sheet_name": sheet_name,
                "columns": dataframe.columns.tolist()
            })

    return extracted_data
