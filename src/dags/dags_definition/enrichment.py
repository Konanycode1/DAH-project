from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from common.enrichment import enrichment_order


def enrichment_orders(**kwargs):
    print("enrichment des commandes...")
    date_obj = datetime.fromisoformat(kwargs["date"])
    print(date_obj)
    enrichment_order(date_obj)
    

# def enrichment_customers(**kwargs):
#     print("enrichment des clients...")
#     date_obj = datetime.fromisoformat(kwargs["date"])
#     print(date_obj)
#     enrichment_clients(date_obj)

# def enrichment_products(**kwargs):
#     print("enrichment des produits...")
#     date_obj = datetime.fromisoformat(kwargs["date"])
#     print(date_obj)
#     enrichment_product(date_obj)

default_args = {
    "owner": "airflow",
    "retries":1,
    "retry_delay":timedelta(minutes=5)
}    
with DAG(
    dag_id='daily_ecommerce_enrichment',
    default_args=default_args,
    description="DAG journalier pour enrichement orders, customers, products",
    schedule="@daily",  # exécution quotidienne
    start_date=datetime(2024, 5, 1),
    catchup=False,
    tags=["ecommerce", "enrichment"],
) as dag:
    t1 = PythonOperator(
        task_id="enrichment_orders",
        python_callable=enrichment_orders,
        op_kwargs={"date": "{{ data_interval_start }}"},
    )

    # t2 = PythonOperator(
    #     task_id="enrichment_customers",
    #     python_callable=enrichment_customers,
    #     op_kwargs={"date": "{{ data_interval_start }}"},
    # )

    # t3 = PythonOperator(
    #     task_id="enrichment_products",
    #     python_callable=enrichment_products,
    #     op_kwargs={"date": "{{ data_interval_start }}"},
    # )

    [t1]