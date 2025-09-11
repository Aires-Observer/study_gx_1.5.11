import great_expectations as gx # great_expectations==1.5.11
import great_expectations.expectations as gxe


#######################################
#  同一条期望校验同一列的结果覆盖问题   #
#######################################

# 前面已经尝试通过期望组合来规避跳过空值的问题，但是又产生了新的问题
# 如果有两条验证规则都校验同一个字段，并且都用了组合期望的方式来解决跳过空值的问题
# 本质上是expect_column_values_to_not_be_null对一个字段验证了两次，只会选取首次验证的结果
# 此时就可以考虑通过row_condition这个参数来解决问题
# 需要注意的是，row_condition的条件是基于pandas的查询语法和spark sql的查询语法

import os
import sys
current_dir = os.path.dirname(os.path.realpath(__file__))
project_dir = os.path.dirname(current_dir)
sys.path.append(project_dir)
from custom_expectations import ExpectColumnValuesToBeSpecificDay, ExpectColumnValuesToMatchDateFormat
from utils.pare_gx_result import ParsedGXResult
current_dir = os.path.dirname(os.path.realpath(__file__))
test_data_dir = os.path.join(project_dir, "test_data")
# 获取pandas batch
context = gx.get_context()
pandas_source = context.data_sources.add_pandas_filesystem(name="pandas_source_07", base_directory=test_data_dir)
pandas_asset = pandas_source.add_csv_asset(name="pandas_asset_07", glob_directive="test_data_02.csv")
batch = pandas_asset.get_batch(pandas_asset.build_batch_request())
print("进行校验的batch:\n", batch.data.dataframe)
# 获取spark batch
spark_source = context.data_sources.add_spark_filesystem(name="spark_source_07", base_directory=test_data_dir)
spark_asset = spark_source.add_csv_asset(name="spark_asset_07", glob_directive="test_data_02.csv", header=True)
spark_batch = spark_asset.get_batch(spark_asset.build_batch_request())
print("进行校验的batch:")
spark_batch.data.dataframe.show()
# 定义pandas suite
pandas_suite = context.suites.add(gx.ExpectationSuite(name="pandas_suite_07"))
pandas_expectations = [
    ExpectColumnValuesToMatchDateFormat(column="order_date_x", date_format="YYYY-MM-DD", meta={"Rule": "R0001"}),
    gxe.ExpectColumnValuesToNotBeNull(column="order_date_x", meta={"Rule": "R0001"}, \
                                      row_condition="index > -1", condition_parser="pandas"),
    ExpectColumnValuesToBeSpecificDay(column="order_date_x", day_of_week=1, meta={"Rule": "R0002"}),
    gxe.ExpectColumnValuesToNotBeNull(column="order_date_x", meta={"Rule": "R0002"}, \
                                      row_condition="index > -2", condition_parser="pandas"),
]
for expectation in pandas_expectations:
    pandas_suite.add_expectation(expectation)
# 定义spark suite, 注意row_condition的条件语法不同
spark_suite = context.suites.add(gx.ExpectationSuite(name="spark_suite_07"))
spark_expectations = [
    ExpectColumnValuesToMatchDateFormat(column="order_date_x", date_format="YYYY-MM-DD", meta={"Rule": "R0001"}),
    gxe.ExpectColumnValuesToNotBeNull(column="order_date_x", meta={"Rule": "R0001"}, \
                                      row_condition="1=1", condition_parser="spark"),
    ExpectColumnValuesToBeSpecificDay(column="order_date_x", day_of_week=1, meta={"Rule": "R0002"}),
    gxe.ExpectColumnValuesToNotBeNull(column="order_date_x", meta={"Rule": "R0002"}, \
                                      row_condition="2=2", condition_parser="spark"),
]
for expectation in spark_expectations:
    spark_suite.add_expectation(expectation)
# 定义结果输出格式
result_format = {
    "result_format": "COMPLETE",
    "unexpected_index_column_names": ["index"],
    "return_unexpected_index_query": True
}
# 进行校验并保存结果
pandas_results = batch.validate(pandas_suite, result_format=result_format)  
results_dir = os.path.join(os.path.dirname(current_dir), "validation_results")
with open(os.path.join(results_dir, "validation_results_07_pandas.json"), "w") as f:
    f.write(str(pandas_results))
pandas_result_df = ParsedGXResult(pandas_results).get_dataframe()
print("解析后的 Pandas 结果:\n", pandas_result_df)

spark_results = spark_batch.validate(spark_suite, result_format=result_format)
with open(os.path.join(results_dir, "validation_results_07_spark.json"), "w") as f:
    f.write(str(spark_results))
spark_result_df = ParsedGXResult(spark_results).get_dataframe()
print("解析后的 Spark 结果:\n", spark_result_df)

# TODO 测试读取不同的数据源，minio/数据库等
# TODO 能否跨asset校验
# TODO 自定义其他种类的期望