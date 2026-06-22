FROM quay.io/jupyter/pyspark-notebook:latest

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/workspace/src \
    PROJECT_DATA_DIR=/workspace/data \
    PROJECT_RAW_DATA_DIR=/workspace/data/raw \
    PROJECT_PROCESSED_DATA_DIR=/workspace/data/processed

USER root
WORKDIR /workspace

COPY requirements.txt README.md ./
COPY src ./src
RUN chown -R "${NB_UID}:${NB_GID}" /workspace

USER ${NB_UID}
RUN python -m pip install --upgrade pip \
    && python -m pip install -r requirements.txt

EXPOSE 8888

CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--IdentityProvider.token="]
