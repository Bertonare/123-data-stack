FROM python:3.10-slim

WORKDIR /opt/dagster/app

# Install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Create a place to store dagster internal metadata
ENV DAGSTER_HOME=/opt/dagster/dagster_home
RUN mkdir -p $DAGSTER_HOME
COPY workspace.yaml $DAGSTER_HOME

# The code will be mounted from the host
EXPOSE 3000

CMD ["dagster", "dev", "-w", "/opt/dagster/dagster_home/workspace.yaml", "-h", "0.0.0.0", "-p", "3000"]
