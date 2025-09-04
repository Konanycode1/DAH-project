import os.path
from datetime import datetime
import io
import pandas as pd


DATA_DIR = "data"
CLEANED_DATA_DIR = os.path.join(DATA_DIR, "cleaned_data")
ENRICHMENT_DATA_DIR = os.path.join(DATA_DIR, "enriched_data")

# Chargement des données
# Chargement des données
def load_dataset(file_path: str, file_type: str) -> pd.DataFrame:
    file_type = file_type.lower()

    if file_type == "csv":
        return pd.read_csv(file_path)
    elif file_type in ["xls", "xlsx", "excel"]:
        return pd.read_excel(file_path)
    elif file_type == "parquet":
        return pd.read_parquet(file_path)
    else:
        raise ValueError(f"Type de fichier non supporté: {file_type}")


def convert_date_columns(df: pd.DataFrame, date_columns: list) -> pd.DataFrame:
    for col in date_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')
    return df

def create_column_datetime_parts(df: pd.DataFrame, date_column: str) -> pd.DataFrame:
    if date_column in df.columns:
        # df[f"day"] = df[date_column].dt.day
        df[f"month"] = df[date_column].dt.month
        df[f"year"] = df[date_column].dt.year
    return df
def calculate_total_price(df: pd.DataFrame, price_column: str, quantity_column: str, total_column: str) -> pd.DataFrame:
    if price_column in df.columns and quantity_column in df.columns:
        df[total_column] = df[price_column] * df[quantity_column]
    return df

def calculate_totalprice_by_order(df: pd.DataFrame, order_id_column: str, total_column: str, aggregated_column: str) -> pd.DataFrame:
    if order_id_column in df.columns and total_column in df.columns:
        order_totals = df.groupby(order_id_column)[total_column].sum().reset_index()
        order_totals.rename(columns={total_column: aggregated_column}, inplace=True)
        df = df.merge(order_totals, on=order_id_column, how='left')
    return df
def calculate_total_price_order_by_year(df: pd.DataFrame, order_id_column: str, total_column: str, year_column: str, aggregated_column: str) -> pd.DataFrame:
    if order_id_column in df.columns and total_column in df.columns and year_column in df.columns:
        order_year_totals = df.groupby([order_id_column, year_column])[total_column].sum().reset_index()
        order_year_totals.rename(columns={total_column: aggregated_column}, inplace=True)
        df = df.merge(order_year_totals, on=[order_id_column, year_column], how='left')
    return df

def sales_by_year_month(df: pd.DataFrame, date_column: str, total_column: str, year_column: str, month_column: str, aggregated_column: str) -> pd.DataFrame:
    if date_column in df.columns and total_column in df.columns:
        df[year_column] = df[date_column].dt.year
        df[month_column] = df[date_column].dt.month
        sales_totals = df.groupby([year_column, month_column])[total_column].sum().reset_index()
        sales_totals.rename(columns={total_column: aggregated_column}, inplace=True)
        df = df.merge(sales_totals, on=[year_column, month_column], how='left')
    return df

def count_order_by_customer(df: pd.DataFrame, customer_id_column: str, order_id_column: str, aggregated_column: str) -> pd.DataFrame:
    if customer_id_column in df.columns and order_id_column in df.columns:
        order_counts = df.groupby(customer_id_column)[order_id_column].nunique().reset_index()
        order_counts.rename(columns={order_id_column: aggregated_column}, inplace=True)
        df = df.merge(order_counts, on=customer_id_column, how='left')
    return df

def total_spend_by_customer(df: pd.DataFrame, customer_id_column: str, total_column: str, aggregated_column: str) -> pd.DataFrame:
    if customer_id_column in df.columns and total_column in df.columns:
        spend_totals = df.groupby(customer_id_column)[total_column].sum().reset_index()
        spend_totals.rename(columns={total_column: aggregated_column}, inplace=True)
        df = df.merge(spend_totals, on=customer_id_column, how='left')
    return df

# Stock journalier = (stock initial – commandes)
def daily_stock_level(df: pd.DataFrame, product_id_column: str, quantity_column: str, date_column: str, stock_column: str) -> pd.DataFrame:
    if product_id_column in df.columns and quantity_column in df.columns and date_column in df.columns:
        df = df.sort_values(by=[product_id_column, date_column])
        df[stock_column] = df.groupby(product_id_column)[quantity_column].cumsum()
    return df

def enrichment_order(date: datetime):

    base_folder  = os.path.join(f"{CLEANED_DATA_DIR}","orders")
    file_path = os.path.join(base_folder,str(date.year),f"{date.month}",f"{date.day}.csv")
    print(file_path)
    if not os.path.exists(file_path):
        print(f"[INFO] Le fichier pour la date {date.strftime('%Y-%m-%d')} n'est pas encore disponible : {file_path}")
        return
    
    # extraction
    df_orders = load_dataset(file_path, "csv")
    print(f"[INFO] Fichier chargé avec succès : {file_path}")
    #cconvert les colonnes de date
    df_orders = convert_date_columns(df_orders, ["order_date"])
    # création des colonnes year et month
    df_orders = create_column_datetime_parts(df_orders, "order_date")
    # calcul du total_price
    df_orders = calculate_total_price(df_orders, "price", "quantity", "total_price")
    # calcul du total_price par order_id
    df_orders = calculate_totalprice_by_order(df_orders, "order_id", "total_price", "total_price_per_order")
    # calcul du total_price par order_id et year
    df_orders = calculate_total_price_order_by_year(df_orders, "order_id", "total_price", "year", "total_price_per_order_year")
    # calcul des ventes par year et month
    df_orders = sales_by_year_month(df_orders, "order_date", "total_price", "year", "month", "sales_per_year_month")
    # calcul du nombre de commandes par customer_id
    df_orders = count_order_by_customer(df_orders, "customer_id", "order_id", "number_of_orders_per_customer")
 
    # calcul du total dépensé par customer_id
    df_orders = total_spend_by_customer(df_orders, "customer_id", "total_price", "total_spent_per_customer")

    # calcul du stock journalier par product_id
    df_orders = daily_stock_level(df_orders, "product_id", "quantity", "order_date", "daily_stock_level")

    print(df_orders.head())

    # sauvegarde
    os.makedirs(f"{ENRICHMENT_DATA_DIR}/orders/{date.year}/{date.month}", exist_ok=True)
    enriched_file_path = os.path.join(f"{ENRICHMENT_DATA_DIR}/orders/{date.year}/{date.month}", f"{date.day}.csv")
    df_orders.to_csv(enriched_file_path, index=False)
    print(f"[INFO] Fichier enrichi sauvegardé avec succès : {enriched_file_path}")



if __name__=="__main__":

    enrichment_order(datetime.strptime("2024-05-7", "%Y-%m-%d"))

    print("Module de enrichissement prêt à être utilisé.")

