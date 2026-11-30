"""Weekly pipeline for the original Ames and King County datasets."""
from datetime import timedelta
import pendulum
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup

with DAG(
    dag_id='residential_market_pipeline',
    start_date=pendulum.datetime(2026,1,1,tz='Asia/Ho_Chi_Minh'),
    schedule='0 0 * * 1', catchup=False, max_active_runs=1,
    default_args={'retries':2,'retry_delay':timedelta(minutes=5)},
    tags=['data-engineering','real-estate','machine-learning'],
    description='Kiểm tra, xử lý và huấn luyện Ames và King County',
) as dag:
    previous=None
    for market in ['ames','king_county']:
        with TaskGroup(group_id=market) as group:
            prior=None
            for stage in ['check','ingest','process','quality','train','warehouse']:
                task=BashOperator(
                    task_id=stage,
                    bash_command=f'/opt/mlenv/bin/python /opt/project/pipeline/us.py {stage} {market}',
                    env={'MARKET_RUN_KEY':'{{ run_id }}','MARKET_LAKE':'/opt/project/data_lake','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'2'},
                    append_env=True, execution_timeout=timedelta(hours=2),
                )
                if prior:prior >> task
                prior=task
        if previous:previous >> group
        previous=group
