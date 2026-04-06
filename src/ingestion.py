import pandas as pd
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataIngestor:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def load_and_clean_data(self) -> pd.DataFrame:
        if not os.path.exists(self.file_path):
            logger.error(f"File not found: {self.file_path}")
            raise FileNotFoundError(f"File not found: {self.file_path}")
        
        logger.info(f"Loading data from {self.file_path}")
        df = pd.read_csv(self.file_path)

        # Normalize column names (strip whitespace, maybe replace some standard names)
        df.columns = df.columns.str.strip()
        
        # Clean missing/null values
        # Depending on the requirement, we can drop them or fill them.
        # But instructions say "Handle edge cases: Missing values, Invalid numeric formats, Duplicate records"
        
        original_len = len(df)
        df.drop_duplicates(inplace=True)
        logger.info(f"Dropped {original_len - len(df)} duplicate records.")

        # Convert to numeric where appropriate, handle invalid formats
        numeric_cols = [
            'Market Cap(in B USD)', 'Revenue', 'Gross Profit', 'Net Income',
            'Earning Per Share', 'EBITDA', 'Share Holder Equity',
            'Cash Flow from Operating', 'Cash Flow from Investing',
            'Cash Flow from Financial Activities', 'Current Ratio',
            'Debt/Equity Ratio', 'ROE', 'ROA', 'ROI', 'Net Profit Margin',
            'Free Cash Flow per Share', 'Return on Tangible Equity',
            'Number of Employees', 'Inflation Rate(in US)'
        ]

        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # We can fill missing numeric values with 'Unknown' initially or dropna.
        # Let's fill NaNs so we don't lose the whole row for 1 missing metric.
        # The prompt says "Handle missing values: Explicitly mention missing values" in generation, 
        # so representing them as 'Missing' in text makes sense.
        # Convert all columns to object type before filling to allow the string "Missing" 
        # alongside numeric values (e.g., float64) without raising TypeErrors.
        df = df.astype(object).fillna('Missing')
        
        return df

    def convert_to_documents(self, df: pd.DataFrame) -> list[dict]:
        """
        Convert dataframe into structured text formats.
        Format: "Company: <name> | Year: <year> | Revenue: <value>..."
        """
        documents = []
        for index, row in df.iterrows():
            text_parts = []
            for col in df.columns:
                val = row[col]
                text_parts.append(f"{col}: {val}")
            
            structured_text = " | ".join(text_parts)
            
            # create metadata
            metadata = {
                "company": str(row.get("Company", "Unknown")),
                "year": str(row.get("Year", "Unknown")),
                "category": str(row.get("Category", "Unknown"))
            }

            documents.append({
                "page_content": structured_text,
                "metadata": metadata,
                "id": str(index)
            })
        
        logger.info(f"Converted {len(documents)} rows into documents.")
        return documents

    def process(self):
        df = self.load_and_clean_data()
        docs = self.convert_to_documents(df)
        return docs

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "Financial Statements.csv")
    ingestor = DataIngestor(data_path)
    docs = ingestor.process()
    print(f"Processed {len(docs)} documents. Example:")
    print(docs[0])
