import great_expectations as gx # great_expectations==1.5.11
import great_expectations.expectations as gxe
from great_expectations import ExpectationSuite
import os

###################################
#   读取本地的CSV文件进行数据验证  #
###################################
current_dir = os.path.dirname(os.path.realpath(__file__))
data_folder = os.path.join(os.path.dirname(current_dir), "test_data")

# 1. 获取GX context
context = gx.get_context()

# 2. 创建本地文件数据源，这里使用本地目录作为数据源
data_source_name = "data_source_01"
data_source = context.data_sources.add_pandas_filesystem(
    name=data_source_name, base_directory=data_folder
)

# 3. 创建数据资产
asset_name = "data_asset_01"
data_asset = data_source.add_csv_asset(
    name=asset_name, glob_directive="*_01.csv"
) # glob_directive参数用于指定文件名匹配模式
# 如果不使用 glob_directive，默认值为 "*.csv"，匹配所有CSV文件
# 数据源目录下的所有文件都会被纳入数据资产，但是使用get_batch时只会读取第一个文件的数据

# 4. 创建批处理请求
batch_request = data_asset.build_batch_request()
batch = data_asset.get_batch(batch_request)
print("进行校验的batch:\n", batch.data.dataframe.head())

# 5. 创建期望套件
suite_name = "suite_01"
suite: ExpectationSuite = context.suites.add(gx.ExpectationSuite(name=suite_name))

# 6. 向套件添加多种期望，这里演示部分内置期望，可用期望可以在gxe模块中找到
# 可以单独对每个期望设置result_format, 默认是"BASIC"
expectations = [
    # 6.1 列存在性与列类型
    gxe.ExpectColumnToExist(column="order_id"),
    gxe.ExpectColumnToExist(column="pay_date"),
    gxe.ExpectColumnValuesToBeOfType(column="order_id", type_="int64"),
    gxe.ExpectColumnValuesToBeOfType(column="order_date", type_="int64"),
    # 6.2 非空与唯一性
    gxe.ExpectColumnValuesToNotBeNull(column="price"),
    gxe.ExpectColumnValuesToNotBeNull(column="payment_method"),
    gxe.ExpectColumnValuesToBeUnique(column="order_id"),
    gxe.ExpectColumnValuesToBeUnique(column="status"),
    # 6.3 数值范围
    gxe.ExpectColumnValuesToBeBetween(column="product_id", min_value=100, max_value=200),
    gxe.ExpectColumnValuesToBeBetween(column="price", min_value=200),
    gxe.ExpectColumnValuesToBeBetween(column="discount", min_value=0.2),
    gxe.ExpectColumnMeanToBeBetween(column="product_id", min_value=10, max_value=200),
    # 6.4 集合与成员
    gxe.ExpectColumnValuesToBeInSet(column="status", value_set=["paid", "pending", "cancelled", "refunded"]),
    gxe.ExpectColumnValuesToBeInSet(column="payment_method", value_set=["credit_card", "paypal", "bank_transfer", "cash"]),
    gxe.ExpectColumnValuesToNotBeInSet(column="city", value_set=["Passed", "Failed"]),
    gxe.ExpectColumnValuesToNotBeInSet(column="status", value_set=["Paid", "pending", "Cancelled", "Refunded"]),
    # 6.5 字符串相关
    gxe.ExpectColumnValuesToMatchStrftimeFormat(column="order_date", strftime_format="%Y-%m-%d"),
    gxe.ExpectColumnValuesToMatchRegex(column="payment_method", regex=r"^.*_.*$"),
    # 6.6 表级别
    gxe.ExpectTableRowCountToBeBetween(min_value=25, max_value=45),
    gxe.ExpectTableColumnCountToBeBetween(min_value=5, max_value=18),
    # 6.7 日期与时间
    gxe.ExpectColumnValuesToBeDateutilParseable(column="order_date"),
    # 6.8 规律
    gxe.ExpectColumnValuesToBeIncreasing(column="discount"),
]
for expectation in expectations:
    suite.add_expectation(expectation)

# 7. 统一设置输出格式
# 也可以在实例化期望类时对每个期望单独设置result_format
# e.g. gxe.ExpectColumnValuesToBeBetween(column="price", min_value=200, result_format="COMPLETE")
result_format = {
    "result_format": "COMPLETE", # 输出结果的详细程度，包括BASIC、SUMMARY、COMPLETE
    "unexpected_index_column_names": ["order_id"], # 返回非期望值的同时返回其对应的order_id列的值
    "return_unexpected_index_query": True # 返回非期望值的查询语句
}
# 注意这里使用了unexpected_index_column_names参数后，输出的result结构会有细微改变
# partial_unexpected_index_list和unexpected_index_list会从list(int)变为list(dict)
# 每个dict中包含了order_id列和期望校验列的值，可以理解为主键列

# 7. 执行数据验证
validation_results = batch.validate(suite, result_format=result_format)  
# 通过调用validate()方法来执行上面添加的校验规则的验证并返回校验结果
# 校验结果是一个类似json的字典对象, 包含了每个期望规则的验证结果
# 结果中会包含每个期望规则的验证状态、失败的行数、异常值等信息

# 8. 保存验证结果到本地JSON文件
validation_results_dir = os.path.join(os.path.dirname(current_dir), "validation_results")
with open(os.path.join(validation_results_dir, "validation_results_01.json"), "w") as f:
    f.write(str(validation_results))
