import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import os
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Load the variables from the .env file
load_dotenv()

# set the connection parameters
user = os.getenv('DB_USER')
password = os.getenv('DB_PASSWORD')
host = os.getenv('DB_HOST')
port = os.getenv('DB_PORT')
service = os.getenv('DB_SERVICE')

connection_params = {
    'user': user,
    'password': password,
    'host': host,
    'port': port,
    'service_name': service
}

def run_analysis(): 
    engine = None
    try: 
        # 1. Create the SQLAlchemy engine for Oracle
        # Format: oracle+oracledb://user:password@host:port/?service_name=name
        conn_url = (
            f"oracle+oracledb://{connection_params['user']}:{connection_params['password']}@"
            f"{connection_params['host']}:{connection_params['port']}/"
            f"?service_name={connection_params['service_name']}"
        )
        engine = create_engine(conn_url)

        # --- Chart 1: Total Revenue by Source ---
        revenue_query = """
        SELECT 
            s.source,
            COUNT(DISTINCT s.session_id) AS total_sessions,
            COUNT(DISTINCT o.order_id) AS total_orders,
            ROUND((COUNT(DISTINCT o.order_id) / NULLIF(COUNT(DISTINCT s.session_id), 0)) * 100, 2) || '%' AS conversion_rate,
            SUM(o.total_usd) AS total_revenue
        FROM 
            sessions s
        LEFT JOIN 
            orders o ON s.customer_id = o.customer_id
        GROUP BY 
            s.source
        ORDER BY 
            total_revenue DESC
        """

        # Using engine instead of connection object
        df_revenue = pd.read_sql(revenue_query, con=engine) 
        df_revenue.columns = [col.lower() for col in df_revenue.columns]
        
        plt.figure(figsize=(10, 6))
        ax = sns.barplot(
            data=df_revenue, 
            x='source',          
            y='total_revenue',   
            hue='source',        
            palette='magma', 
            legend=False
        )
        
        fmt = '${x:,.0f}'
        tick = mtick.StrMethodFormatter(fmt)
        ax.yaxis.set_major_formatter(tick)

        plt.title('Total Revenue by Source', fontsize=15)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('charts/total_revenue_by_source.png')
        print("✅ Chart saved: charts/total_revenue_by_source.png")


        # --- Market opt in percentage ---
        market_query = """
        WITH purchaser_data AS (
            SELECT DISTINCT c.customer_id, c.marketing_opt_in
            FROM customers c
            JOIN orders o ON c.customer_id = o.customer_id
        )   
        SELECT 
            COUNT(*) AS total_purchasers,
            SUM(CASE WHEN marketing_opt_in = 1 THEN 1 ELSE 0 END) AS opted_in_count,
            ROUND(100 * SUM(CASE WHEN marketing_opt_in = 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct_opted_in,
            SUM(CASE WHEN marketing_opt_in = 0 THEN 1 ELSE 0 END) AS not_opted_in_count,
            ROUND(100 * SUM(CASE WHEN marketing_opt_in = 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct_not_opted_in
        FROM purchaser_data
        """

        market_opt = pd.read_sql(market_query, con=engine)
        market_opt.columns = [col.lower() for col in market_opt.columns]

        print("\n--- Marketing Opt-in Analysis Results ---")

        opt_in_rate = market_opt['pct_opted_in'].iloc[0]
        print(f"Summary: {opt_in_rate}% of your purchasers are opted into marketing.")

        # Extract raw counts using lowercase names
        opted_in_val = market_opt['opted_in_count'].iloc[0]
        not_opted_in_val = market_opt['not_opted_in_count'].iloc[0]

        # Data for plotting
        # Add comma formatting to the labels for readability
        labels = [f'Opted In\n({opted_in_val:,})', f'Not Opted In\n({not_opted_in_val:,})']
        sizes = [opted_in_val, not_opted_in_val]
        # Nice professional colors: Blue for "Yes", Gray for "No"
        colors = ['#3498db', '#95a5a6']
        # Slightly "explode" the first slice (Opted In) to highlight it
        explode = (0.05, 0)  

        plt.figure(figsize=(8, 8))
        plt.pie(sizes, explode=explode, labels=labels, colors=colors, autopct='%1.1f%%', shadow=False, startangle=90, textprops={'fontsize': 12})

        plt.title('Share of Purchasers by Marketing Opt-in Status', fontsize=16)
        plt.axis('equal')  # Ensures that pie is drawn as a circle.
        plt.tight_layout()

        pie_chart_path = 'charts/marketing_opt_in_pie.png'
        plt.savefig(pie_chart_path)
        print(f"✅ Chart saved: {pie_chart_path}")
        plt.close()


        # --- Cart abandonment rate ---
        abandonment_query = """
        SELECT 
            ROUND(
                (SUM(CASE WHEN has_purchase = 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0)) * 100, 
                2
            ) || '%' AS abandonment_rate
        FROM (
            SELECT 
                SESSION_ID,
                MAX(CASE WHEN EVENT_TYPE = 'add_to_cart' THEN 1 ELSE 0 END) AS has_cart,
                MAX(CASE WHEN EVENT_TYPE = 'purchase' THEN 1 ELSE 0 END) AS has_purchase
            FROM EVENTS
            GROUP BY SESSION_ID
        )
        WHERE has_cart = 1
        """

        df_abandon = pd.read_sql(abandonment_query, con=engine)
        df_abandon.columns = [col.lower() for col in df_abandon.columns]

        if not df_abandon.empty:
            rate = df_abandon['abandonment_rate'].iloc[0]
            print("\n--- Cart Abandonment Rate ---")
            print(f"Cart Abandonment Rate: {rate}")
        else:
            print("No 'add_to_cart' events found in the dataset.")

    except Exception as e:
        print(f"❌ Error: {e}")

    finally:
        # SQLAlchemy engines don't need to be manually closed like connections, 
        # but you can dispose of the pool if the script is finished.
        if engine:
            engine.dispose()

if __name__ == "__main__":
    if not os.path.exists('charts'):
        os.makedirs('charts')
    run_analysis()