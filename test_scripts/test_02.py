import great_expectations as gx # great_expectations==1.5.11

#############################
#   使用自定义期望进行校验   #
#############################

import os
import sys
current_dir = os.path.dirname(os.path.realpath(__file__))
project_dir = os.path.dirname(current_dir)
sys.path.append(project_dir)
from custom_expectations import (
    ExpectColumnValuesToBeSpecificDay,
    ExpectColumnValuesToMeetDateCondition,
    ExpectColumnsArithmeticToEqualsResultColumn,
    ExpectColumnPairValuesToMeetCompareCondition,
    ExpectColumnPairDaysDiffToMeetCondition,
    ExpectColumnValuesToMatchDateFormat
)
data_folder = os.path.join(project_dir, "test_data")
context = gx.get_context()

data_source_name = "data_source_02"
data_source = context.data_sources.add_pandas_filesystem(
    name=data_source_name, base_directory=data_folder
)

asset_name = "data_asset_02"
data_asset = data_source.add_csv_asset(
    name=asset_name, glob_directive="*_02.csv"
)

batch_request = data_asset.build_batch_request()
batch = data_asset.get_batch(batch_request)
print("进行校验的batch:\n", batch.data.dataframe.head())

suite_name = "suite_02"
suite = context.suites.add(gx.ExpectationSuite(name=suite_name))

expectations = [
    # 单列自定义期望校验
    ExpectColumnValuesToBeSpecificDay(column="order_date_x", day_of_week=1),
    ExpectColumnValuesToMeetDateCondition(column="order_date_x", operator="<=", date="2025-09-03"),
    ExpectColumnValuesToMatchDateFormat(column="order_date_x", date_format="YYYY-MM-DD"),
    # 双列自定义期望校验
    ExpectColumnPairValuesToMeetCompareCondition(column_A="price", column_B="sale_price", operator=">"),
    ExpectColumnPairDaysDiffToMeetCondition(column_A="product_date", column_B="order_date_y", operator=">=", days=7),
    # 多列自定义期望校验
    ExpectColumnsArithmeticToEqualsResultColumn(expr="{0}*{1}", column_list=["list_price", "discount_y", "sale_price"], tolerance=1e-2)
]
for expectation in expectations:
    suite.add_expectation(expectation)

result_format = {
    "result_format": "COMPLETE",
    "unexpected_index_column_names": ["order_id"],
    "return_unexpected_index_query": True
}
validation_results = batch.validate(suite, result_format=result_format)  
validation_results_dir = os.path.join(os.path.dirname(current_dir), "validation_results")
with open(os.path.join(validation_results_dir, "validation_results_02.json"), "w") as f:
    f.write(str(validation_results))