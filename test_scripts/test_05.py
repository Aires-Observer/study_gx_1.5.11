import great_expectations as gx # great_expectations==1.5.11
import pandas as pd
import great_expectations.expectations as gxe
from pyspark.sql import SparkSession

#######################################################
#  直接使用DataFrame进行数据验证（支持Pandas和Spark）   #
#######################################################

import os
import sys
current_dir = os.path.dirname(os.path.realpath(__file__))
project_dir = os.path.dirname(current_dir)
sys.path.append(project_dir)
from custom_expectations import ExpectColumnValuesToBeSpecificDay
current_dir = os.path.dirname(os.path.realpath(__file__))
test_data_path = os.path.join(project_dir, "test_data/test_data_01.csv")
pandas_df = pd.read_csv(test_data_path)
spark_session = SparkSession.builder.appName("test_05").getOrCreate()
spark_df = spark_session.read.csv(test_data_path, header=True)

context = gx.get_context()

# pandas可以直接使用read_dataframe传DataFrame
pandas_source = context.data_sources.add_pandas(name="pandas_source_05")
pandas_batch = pandas_source.read_dataframe(dataframe=pandas_df)
print("进行校验的pandas batch:\n", pandas_batch.data.dataframe)
# spark需要先注册asset，再通过build_batch_request传DataFrame
spark_asset = context.data_sources\
              .add_spark(name="spark_source_05")\
              .add_dataframe_asset(name="spark_asset_05")
spark_batch_request = spark_asset.build_batch_request(options={"dataframe": spark_df})
spark_batch = spark_asset.get_batch(spark_batch_request)
print("进行校验的spark batch:")
spark_batch.data.dataframe.show()

suite = context.suites.add(gx.ExpectationSuite(name="suite_05"))
expectations = [
    gxe.ExpectColumnValuesToNotBeNull(column="payment_method"),
    gxe.ExpectColumnValuesToBeBetween(column="product_id", min_value=100, max_value=200),
    ExpectColumnValuesToBeSpecificDay(column="order_date", day_of_week=1)
]
for expectation in expectations:
    suite.add_expectation(expectation)

pandas_results = pandas_batch.validate(suite)  
results_dir = os.path.join(os.path.dirname(current_dir), "validation_results")
with open(os.path.join(results_dir, "validation_results_05_pandas.json"), "w") as f:
    f.write(str(pandas_results))

spark_results = spark_batch.validate(suite)
with open(os.path.join(results_dir, "validation_results_05_spark.json"), "w") as f:
    f.write(str(spark_results))

# TODO 读取不同的数据源，minio 数据库等
# TODO 结合expect_column_values_to_not_be_null
# TODO row_condition的使用
# TODO 如何跨asset校验
