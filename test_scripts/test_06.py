import great_expectations as gx # great_expectations==1.5.11
import great_expectations.expectations as gxe


################################
#  处理GX校验中空值跳过的问题   #
################################

# GX的内置期望和自定义的期望都会跳过空值，即结果json中的missing_count
# 但是实际数据校验中我们常常期待输出的失败结果是包括空值及其对应索引行的
# 这是GX验证中非常底层的逻辑，目前没有什么好的方法能避免跳过
# 如果想输出的结果中包含空值的行，可以通过结合expect_column_values_to_not_be_null期望验证
# 从GX提取结果时通过meta来统一取出来

import os
import sys
current_dir = os.path.dirname(os.path.realpath(__file__))
project_dir = os.path.dirname(current_dir)
sys.path.append(project_dir)
from custom_expectations import ExpectColumnValuesToBeSpecificDay
from utils.pare_gx_result import ParsedGXResult
current_dir = os.path.dirname(os.path.realpath(__file__))
test_data_dir = os.path.join(project_dir, "test_data")

context = gx.get_context()
data_source = context.data_sources.add_pandas_filesystem(name="data_source_06", base_directory=test_data_dir)
data_asset = data_source.add_csv_asset(name="data_asset_06", glob_directive="test_data_02.csv")
batch = data_asset.get_batch(data_asset.build_batch_request())
print("进行校验的batch:\n", batch.data.dataframe)

suite = context.suites.add(gx.ExpectationSuite(name="suite_06"))
expectations = [
    gxe.ExpectColumnValuesToBeBetween(column="product_id", min_value=100, max_value=200, meta={"Rule": "R0001"}),
    gxe.ExpectColumnValuesToNotBeNull(column="product_id", meta={"Rule": "R0001"}),
    ExpectColumnValuesToBeSpecificDay(column="order_date_x", day_of_week=1, meta={"Rule": "R0002"}),
    gxe.ExpectColumnValuesToNotBeNull(column="order_date_x", meta={"Rule": "R0002"}),
]
for expectation in expectations:
    suite.add_expectation(expectation)

result_format = {
    "result_format": "COMPLETE",
    "unexpected_index_column_names": ["index"],
    "return_unexpected_index_query": True
}

results = batch.validate(suite, result_format=result_format)  
results_dir = os.path.join(os.path.dirname(current_dir), "validation_results")
with open(os.path.join(results_dir, "validation_results_06.json"), "w") as f:
    f.write(str(results))

result_df = ParsedGXResult(results).get_dataframe()
print("解析后的结果:\n", result_df)

