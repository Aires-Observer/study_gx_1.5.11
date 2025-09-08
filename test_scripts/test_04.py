import great_expectations as gx # great_expectations==1.5.11
import great_expectations.expectations as gxe

###########################
#   glob_directive 参数   #
###########################

import os
import sys
current_dir = os.path.dirname(os.path.realpath(__file__))
project_dir = os.path.dirname(current_dir)
sys.path.append(project_dir)
data_folder = os.path.join(project_dir, "test_data")
context = gx.get_context()

pandas_source = context.data_sources.add_pandas_filesystem(name="pandas_source", base_directory=data_folder)
spark_source = context.data_sources.add_spark_filesystem(name="spark_source", base_directory=data_folder)

# 1. 不使用 glob_directive 参数
asset1 = pandas_source.add_csv_asset(name="data_asset_1")
batch1 = asset1.get_batch(asset1.build_batch_request())
print("进行校验的batch1:\n", batch1.data.dataframe)
# 这里在从数据源读取时没有使用 glob_directive参数
# 默认读取返回的第一个文件test_data_02.csv注册为asset1

# 2. 使用 glob_directive 参数
asset2 = pandas_source.add_csv_asset(name="data_asset_2", glob_directive="test_data_01.csv")
batch2 = asset2.get_batch(asset2.build_batch_request())
print("进行校验的batch2:\n", batch2.data.dataframe)
# 这里从数据源读取时使用 glob_directive参数指定读取test_data_01.csv注册为asset2

# 3. glob_directive 参数支持glob通配符
# * 匹配任意数量的任意字符，包括空字符
# ? 匹配单个任意字符
# [abc] 匹配abc中包含的任意单个字符
# [a-z] 匹配a到z中包含的任意单个字符
asset3 = pandas_source.add_csv_asset(name="data_asset_3", glob_directive="*_01.csv")
batch3 = asset3.get_batch(asset3.build_batch_request())
print("进行校验的batch3:\n", batch3.data.dataframe)
# 这里从数据源读取所有以_01.csv结尾的文件，这里目录下有两个文件符合条件
# 但是asset3只会注册返回的第一个符合条件的文件test_data_01.csv


# TODO 读取不同的数据源，minio 数据库等
# TODO 结合expect_column_values_to_not_be_null
# TODO row_condition的使用
# TODO 如何让配置不止保存在内存中
# TODO 如何跨asset校验
