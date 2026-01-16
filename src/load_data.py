import pandas as pd
import oracledb
import os
import numpy as np

connection_params = {
    'user': "Haadiya_dev",
    'password': "qwee7869",  
    'dsn': "localhost:1521/XEPDB1"
}

def load_all_data(): 
    connection = None
    try: 
        connection = oracledb.connect(**connection_params)
        cursor = connection.cursor()
        print("✅ Connected to the database successfully.")

        datasets = [
            {'file': 'data/customers.csv', 'table': 'customers'}, 
            {'file': 'data/sessions.csv', 'table': 'sessions'},
            {'file': 'data/events.csv', 'table': 'events'}, 
            {'file': 'data/orders.csv', 'table': 'orders'}    
        ]

        schema_map = {
            'customers': ['customer_id', 'age', 'country', 'marketing_opt_in', 'signup_date'],
            'sessions': ['session_id', 'customer_id', 'source', 'device', 'start_time'],
            'events': ['event_id', 'session_id', 'event_timestamp', 'event_type', 'product_id', 'qty', 'amount_usd'],
            'orders': ['order_id', 'customer_id', 'order_time', 'payment_method', 'discount_pct', 'subtotal_usd', 'total_usd', 'source']
        }

        for data in datasets:
            if not os.path.exists(data['file']):
                continue

            # Load CSV
            df = pd.read_csv(data['file'])
            
            # 1. Filter columns
            allowed = schema_map[data['table']]
            df = df[[col for col in df.columns if col in allowed]]

            # 2. Advanced Numeric Fix
            # Force numeric columns to be actual Python Floats or Ints, not "objects"
            num_cols = ['product_id', 'qty', 'amount_usd', 'subtotal_usd', 'total_usd', 'discount_pct', 'age', 'customer_id']
            for col in df.columns:
                if col in num_cols:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

            # 3. Standardize Dates
            for col in df.columns:
                if 'date' in col.lower() or 'time' in col.lower() or 'timestamp' in col.lower():
                    df[col] = pd.to_datetime(df[col], errors='coerce').dt.strftime('%Y-%m-%d %H:%M:%S')

            # 4. Handle Marketing Opt In
            if 'marketing_opt_in' in df.columns:
                df['marketing_opt_in'] = df['marketing_opt_in'].astype(str).str.lower().map(
                    {'true': 1, 'false': 0, '1': 1, '0': 0, '1.0': 1, '0.0': 0}
                ).fillna(0).astype(int)

            print(f"📊 Processing {data['table']} ({len(df)} records)...")

            # Clean NaNs for Oracle
            clean_data = df.replace({np.nan: None}).values.tolist()

            # SQL Builder
            cols_str = ", ".join(df.columns)
            placeholders = []
            for i, col in enumerate(df.columns):
                if 'date' in col.lower():
                    placeholders.append(f"TO_DATE(:{i+1}, 'YYYY-MM-DD HH24:MI:SS')")
                elif 'time' in col.lower() or 'timestamp' in col.lower():
                    placeholders.append(f"TO_TIMESTAMP(:{i+1}, 'YYYY-MM-DD HH24:MI:SS')")
                else:
                    placeholders.append(f":{i+1}")
            
            sql = f"INSERT INTO {data['table']} ({cols_str}) VALUES ({', '.join(placeholders)})"

            # Execute many
            cursor.executemany(sql, clean_data)
            connection.commit()
            print(f"🚀 Successfully loaded {data['table']}!")

        print("\n🎉 ALL DATA LOADED!")

    except Exception as e:
        print(f"❌ Error occurred: {e}")
    finally:
        if connection: connection.close()

if __name__ == "__main__":
    load_all_data()