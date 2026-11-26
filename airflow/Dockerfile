FROM apache/airflow:2.10.5-python3.12
COPY requirements.txt /tmp/project-requirements.txt
RUN pip install --no-cache-dir apache-airflow==2.10.5 -r /tmp/project-requirements.txt
COPY --chown=airflow:root . /opt/hockey
ENV PYTHONPATH=/opt/hockey
