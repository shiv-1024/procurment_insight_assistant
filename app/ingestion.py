import pandas as pd

def load_suppliers(file_path:str):

    df=pd.read_csv(file_path,parse_dates=['contract_end_date'])

    required_columns = [
            "supplier_name",
            "category",
            "region",
            "risk_score",
            "price_index",
            "contract_end_date",
            "notes"
        ]

    if list(df.columns) != required_columns:
        raise ValueError('Unexpected CSV columns')
    
    if df['supplier_name'].duplicated().any():
        raise ValueError('Duplicates supplier names found')

    return df

def convert_to_documents(df:pd.DataFrame):

    documents = []
    ids = []
    metadatas = []

    for index,row in df.iterrows():
        supplier_id = f'SUP-{index + 1:03d}'

        contract_date = (
            row['contract_end_date'].strftime('%Y-%m-%d')
            if pd.notna(row["contract_end_date"])
            else 'Not Available'
        )

        document = f"""
        Supplier: {row['supplier_name']}
        Category: {row['category']}
        Region: {row['region']}
        Risk Score: {row['risk_score']}
        Price Index: {row['price_index']}
        Contract End Date: {contract_date}
        Notes: {row['notes']}
        """.strip()

        metadata = {
                    "supplier_id": supplier_id,
                    "supplier_name": str(row["supplier_name"]),
                    "category": str(row["category"]),
                    "region": str(row["region"]),
                    "risk_score": float(row["risk_score"]),
                    "price_index": float(row["price_index"]),
                    "contract_end_date": contract_date
                }
        
        ids.append(supplier_id)
        documents.append(document)
        metadatas.append(metadata)
        
    return ids, documents, metadatas
        