FROM apache/airflow:2.10.2-python3.11
USER root
RUN apt-get update && apt-get install -y --no-install-recommends openjdk-17-jre-headless procps \
    && rm -rf /var/lib/apt/lists/*
# Java : resolution automatique du chemin (amd64 ou arm64)
RUN ln -s $(dirname $(dirname $(readlink -f $(which java)))) /usr/lib/jvm/java-home
ENV JAVA_HOME=/usr/lib/jvm/java-home
USER airflow
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt
