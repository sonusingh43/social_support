import pandas as pd

def parse_excel(path: str):
    try:
        if path.lower().endswith('.csv'):
            df = pd.read_csv(path)
        else:
            df = pd.read_excel(path)
        return df.to_dict(orient='records')
    except Exception:
        return []
