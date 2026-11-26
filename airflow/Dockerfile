FROM apache/airflow:2.10.5-python3.12
COPY requirements.txt /tmp/project-requirements.txt
RUN python -m venv /opt/airflow/hockey-venv && PIP_USER=false /opt/airflow/hockey-venv/bin/pip install --no-cache-dir -r /tmp/project-requirements.txt
COPY --chown=airflow:root . /opt/hockey
ENV PYTHONPATH=/opt/hockey
