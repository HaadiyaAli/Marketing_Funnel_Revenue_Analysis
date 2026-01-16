# **Marketing Funnel & Revenue Analysis**

### **What is this project?**
This project takes a huge list of nearly **1 million rows** of e-commerce data and turns it into clear business answers. I wanted to find out which marketing channels (like Social Media or Email) make the most money and where customers get "stuck" before buying something.

### **How it works**
1.  **The Data:** I used a large public dataset from **Kaggle** containing customer transactions and website clicks.
2.  **The Database:** I moved all that raw data into an **Oracle SQL** database. This involved cleaning the data so that dates and numbers were formatted correctly so the database could read them.
3.  **The Analysis:** I wrote Python scripts to talk to the database. These scripts ran "queries" to calculate total sales and find out how many people abandoned their shopping carts.
4.  **The Results:** Finally, the project automatically creates professional charts to show the final numbers.

---

### **Key Insights & Results**

#### **1. Revenue Performance**
**Organic Search** is the leading revenue driver, contributing **$10.7 Million** to the total generated revenue.

![Total Revenue by Source](charts/total_revenue_by_source.png)

#### **2. Customer Engagement**
Over **55%** of customers who made a purchase are opted into marketing, showing high potential for future email campaigns.

![Marketing Opt-in Status](charts/marketing_opt_in_pie.png)

#### **3. Funnel Bottlenecks**
The analysis revealed a **58.8% Cart Abandonment Rate**. This means a majority of users add items to their cart but leave before checking out, pointing to a need for checkout process optimization.

---

### **The Tech I Used**
* **Database:** Oracle SQL
* **Language:** Python
* **Tools:** SQLAlchemy, Pandas, Matplotlib & Seaborn

---

### **Installation & Setup**

**Note:** This project requires the e-commerce dataset from [Kaggle](https://www.kaggle.com/datasets/wafaaelhusseini/e-commerce-transactions-clickstream). Download the CSV files and place them in the `data/` folder before starting.

1.  **Install Requirements:** Install the necessary Python libraries using:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Database Setup:** Run `schema.sql` in your Oracle SQL Developer to create the 4 required tables.
3.  **Security:** Create a `.env` file in the root directory and add your Oracle credentials (DB_USER, DB_PASSWORD, etc.) to keep them safe.
4.  **Load Data:** Run `python src/load_data.py` to clean and fill the database.
5.  **Generate Reports:** Run `python src/analysis.py` to perform the analysis and save the charts to the `charts/` folder.