from pyspark.sql import SparkSession
import os

def main():
    spark = SparkSession.builder \
        .appName("EMR Serverless Example") \
        .getOrCreate()

    # Create a simple DataFrame
    data = [("Alice", 25), ("Bob", 30), ("Charlie", 35)]
    columns = ["Name", "Age"]
    df = spark.createDataFrame(data, columns)

    # Write to S3 (LocalStack)
    output_path = "s3a://example/output/people"
    print(f"Writing data to {output_path}")
    
    df.write \
        .mode("overwrite") \
        .parquet(output_path)

    print("Write complete.")
    
    # Verify by reading back
    print("Reading data back...")
    read_df = spark.read.parquet(output_path)
    read_df.show()

if __name__ == "__main__":
    main()
