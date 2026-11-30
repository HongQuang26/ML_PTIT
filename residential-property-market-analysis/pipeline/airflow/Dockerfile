FROM apache/airflow:2.10.5-python3.11
USER root
RUN python -m venv /opt/mlenv && chown -R airflow:root /opt/mlenv
USER airflow
COPY --chown=airflow:root requirements-ml.txt /tmp/requirements-ml.txt
RUN /opt/mlenv/bin/pip install --no-cache-dir -r /tmp/requirements-ml.txt
