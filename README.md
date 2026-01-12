## EMR Serverless LocalStack Example

This project demonstrates how to run Spark jobs tackling S3 on LocalStack, matching an EMR Serverless setup.

### Prerequisites

```
brew install asdf
asdf plugin add java https://github.com/halcyon/asdf-java.git
asdf install java temurin-17.0.17+10
asdf set -u java temurin-17.0.17+10
. ~/.asdf/plugins/java/set-java-home.zsh
java --version
```

### Setup

```bash
docker-compose up -d
```

This starts LocalStack with S3 and EMR Serverless services. It also runs `init.py` to create a bucket named `example`.

### 1. Run Job Locally (Fast Verification)

You can run the Spark job locally using `uv`, connecting to LocalStack S3.

```bash
uv run --with pyspark==4.1.1 spark-submit \
    --packages org.apache.hadoop:hadoop-aws:3.4.1,org.apache.hadoop:hadoop-common:3.4.1,com.amazonaws:aws-java-sdk-bundle:1.12.262 \
    --conf spark.hadoop.fs.s3a.endpoint=http://localhost:4566 \
    --conf spark.hadoop.fs.s3a.access.key=test \
    --conf spark.hadoop.fs.s3a.secret.key=test \
    --conf spark.hadoop.fs.s3a.path.style.access=true \
    --conf spark.hadoop.fs.s3a.impl=org.apache.hadoop.fs.s3a.S3AFileSystem \
    --conf spark.driver.bindAddress=127.0.0.1 \
    --conf spark.driver.host=127.0.0.1 \
    job.py
```

![alt text](image.png)

### 2. Run Job via EMR Serverless (LocalStack)

You can also submit the job to the simulated EMR Serverless API on LocalStack.

**Step 1: Copy job script to S3**
```bash
awslocal s3 cp job.py s3://example/job.py
```

**Step 2: Create Application**
```bash
APPLICATION_ID=$(awslocal emr-serverless create-application \
    --type SPARK \
    --name my-app \
    --release-label emr-6.6.0 \
    --query 'applicationId' \
    --output text)
echo "Application created: $APPLICATION_ID"
```

**Step 3: Submit Job Run**
```bash
JOB_RUN_ID=$(awslocal emr-serverless start-job-run \
    --application-id $APPLICATION_ID \
    --execution-role-arn arn:aws:iam::000000000000:role/emr-serverless-job-role \
    --job-driver '{
        "sparkSubmit": {
            "entryPoint": "s3://example/job.py"
        }
    }' \
    --query 'jobRunId' \
    --output text)
echo "Job submitted: $JOB_RUN_ID"
```

**Step 4: Check Status**
```bash
awslocal emr-serverless get-job-run \
    --application-id $APPLICATION_ID \
    --job-run-id $JOB_RUN_ID
```

## I want just Spark shell access

```bash
uv run --with pyspark==4.1.1 pyspark \
    --packages org.apache.iceberg:iceberg-spark-runtime-4.0_2.13:1.10.1 \
    --conf spark.sql.extensions=org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions \
    --conf spark.sql.catalog.sandbox=org.apache.iceberg.spark.SparkCatalog \
    --conf spark.sql.catalog.sandbox.type=hadoop \
    --conf spark.sql.catalog.sandbox.warehouse=/tmp/warehouse
```