from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from common.transform import transform_clients, transform_order, transform_product


def transform_orders(**kwargs):
    print("transform des commandes...")
    date_obj = datetime.fromisoformat(kwargs["date"])
    print(date_obj)
    transform_order(date_obj)
    

def transform_customers(**kwargs):
    print("transform des clients...")
    date_obj = datetime.fromisoformat(kwargs["date"])
    print(date_obj)
    transform_clients(date_obj)

def transform_products(**kwargs):
    print("transform des produits...")
    date_obj = datetime.fromisoformat(kwargs["date"])
    print(date_obj)
    transform_product(date_obj)

default_args = {
    "owner": "airflow",
    "retries":1,
    "retry_delay":timedelta(minutes=5)
}    
with DAG(
    dag_id='daily_ecommerce_transform',
    default_args=default_args,
    description="DAG journalier pour extraire orders, customers, products",
    schedule="@daily",  # exécution quotidienne
    start_date=datetime(2024, 5, 1),
    catchup=False,
    tags=["ecommerce", "transform"],
) as dag:
    t1 = PythonOperator(
        task_id="transform_orders",
        python_callable=transform_orders,
        op_kwargs={"date": "{{ data_interval_start }}"},
    )

    t2 = PythonOperator(
        task_id="transform_customers",
        python_callable=transform_customers,
        op_kwargs={"date": "{{ data_interval_start }}"},
    )

    t3 = PythonOperator(
        task_id="transform_products",
        python_callable=transform_products,
        op_kwargs={"date": "{{ data_interval_start }}"},
    )

    [t1,t2,t3]