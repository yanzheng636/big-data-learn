# PySpark 实践练习：从入门到精通

## 目录
1. [入门练习](#入门练习)
2. [中级练习](#中级练习)
3. [高级练习](#高级练习)
4. [专家级练习](#专家级练习)
5. [综合项目](#综合项目)

## 入门练习

### 练习1：创建和操作 DataFrame

**目标**: 熟悉 DataFrame 的基本操作

```python
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType

# 1. 创建 SparkSession
spark = SparkSession.builder.appName("Exercise1").getOrCreate()

# 2. 创建员工数据 DataFrame
employee_data = [
    ("Alice", 25, "Engineer", 70000.0),
    ("Bob", 30, "Manager", 90000.0),
    ("Charlie", 35, "Analyst", 65000.0),
    ("Diana", 28, "Engineer", 75000.0),
    ("Eve", 32, "Manager", 85000.0)
]
employee_schema = ["Name", "Age", "Position", "Salary"]
df = spark.createDataFrame(employee_data, employee_schema)

# 3. 显示 DataFrame 内容
df.show()

# 4. 显示 DataFrame 模式
df.printSchema()

# 5. 选择特定列
df.select("Name", "Salary").show()

# 6. 过滤数据 - 年龄大于 30 的员工
df.filter(df.Age > 30).show()

# 7. 按薪资排序（降序）
from pyspark.sql.functions import desc
df.orderBy(desc("Salary")).show()

# 8. 添加新列（奖金：薪资的 10%）
from pyspark.sql.functions import col
df_with_bonus = df.withColumn("Bonus", col("Salary") * 0.10)
df_with_bonus.show()

# 9. 重命名列
df_renamed = df.withColumnRenamed("Position", "JobTitle")
df_renamed.show()

# 10. 基本统计信息
df.describe().show()

# 停止 SparkSession
spark.stop()
```

### 练习2：基础聚合操作

**目标**: 学习基本的聚合操作

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, sum, min, max, count

# 创建 SparkSession
spark = SparkSession.builder.appName("Exercise2").getOrCreate()

# 创建销售数据
sales_data = [
    ("Alice", "Sales", 50000),
    ("Bob", "Sales", 60000),
    ("Charlie", "Engineering", 70000),
    ("Diana", "Engineering", 80000),
    ("Eve", "Marketing", 55000),
    ("Frank", "Sales", 58000),
    ("Grace", "Marketing", 62000)
]
sales_df = spark.createDataFrame(sales_data, ["Name", "Department", "Sales"])

# 1. 计算平均销售额
avg_sales = sales_df.select(avg("Sales")).collect()[0][0]
print(f"平均销售额: {avg_sales}")

# 2. 计算总销售额
total_sales = sales_df.select(sum("Sales")).collect()[0][0]
print(f"总销售额: {total_sales}")

# 3. 找出最高和最低销售额
max_sales = sales_df.select(max("Sales")).collect()[0][0]
min_sales = sales_df.select(min("Sales")).collect()[0][0]
print(f"最高销售额: {max_sales}, 最低销售额: {min_sales}")

# 4. 按部门分组并计算平均销售额
dept_avg = sales_df.groupBy("Department").agg(avg("Sales").alias("AvgSales"))
dept_avg.show()

# 5. 按部门分组并计算部门人数
dept_count = sales_df.groupBy("Department").count()
dept_count.show()

# 6. 按部门分组并计算多个统计量
dept_stats = sales_df.groupBy("Department").agg(
    avg("Sales").alias("AvgSales"),
    sum("Sales").alias("TotalSales"),
    max("Sales").alias("MaxSales"),
    count("*").alias("EmployeeCount")
)
dept_stats.show()

spark.stop()
```

## 中级练习

### 练习3：复杂 DataFrame 操作

**目标**: 使用高级 DataFrame 函数进行数据处理

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *

# 创建 SparkSession
spark = SparkSession.builder.appName("Exercise3").getOrCreate()

# 创建包含复杂数据的 DataFrame
complex_data = [
    ("Alice", "2021-01-15", [85, 90, 92], {"city": "New York", "zip": "10001"}),
    ("Bob", "2021-03-20", [78, 82, 85], {"city": "San Francisco", "zip": "94105"}),
    ("Charlie", "2020-12-10", [95, 90, 88], {"city": "Chicago", "zip": "60601"}),
    ("Diana", "2021-02-28", [88, 92, 95], {"city": "Boston", "zip": "02108"}),
    ("Eve", "2021-05-10", [82, 87, 89], {"city": "Seattle", "zip": "98101"})
]
complex_schema = StructType([
    StructField("Name", StringType(), True),
    StructField("JoinDate", StringType(), True),
    StructField("Scores", ArrayType(IntegerType()), True),
    StructField("Address", StructType([
        StructField("city", StringType(), True),
        StructField("zip", StringType(), True)
    ]), True)
])
df = spark.createDataFrame(complex_data, complex_schema)

# 1. 日期处理
df_with_date = df.withColumn("JoinDate", to_date(col("JoinDate"), "yyyy-MM-dd"))
df_with_date = df_with_date.withColumn("JoinYear", year(col("JoinDate")))
df_with_date = df_with_date.withColumn("JoinMonth", month(col("JoinDate")))

# 2. 数组处理
df_with_array_ops = df_with_date.withColumn("AvgScore", array_avg(col("Scores")))
df_with_array_ops = df_with_array_ops.withColumn("MaxScore", array_max(col("Scores")))
df_with_array_ops = df_with_array_ops.withColumn("ScoreCount", size(col("Scores")))

# 3. 结构体处理
df_with_struct = df_with_array_ops.withColumn("City", col("Address.city"))
df_with_struct = df_with_struct.withColumn("ZipCode", col("Address.zip"))

# 4. 条件处理
df_with_conditions = df_with_struct.withColumn(
    "PerformanceLevel",
    when(col("AvgScore") >= 90, "Excellent")
    .when((col("AvgScore") >= 80) & (col("AvgScore") < 90), "Good")
    .otherwise("Average")
)

# 5. 字符串操作
df_final = df_with_conditions.withColumn("NameUpper", upper(col("Name")))
df_final = df_final.withColumn("NameLength", length(col("Name")))

print("复杂数据处理结果:")
df_final.select(
    "Name", "JoinDate", "AvgScore", "MaxScore", 
    "City", "PerformanceLevel", "NameUpper", "NameLength"
).show(truncate=False)

spark.stop()

# 辅助函数：计算数组平均值（因为 array_avg 可能不可用）
def array_avg_udf(arr):
    if arr and len(arr) > 0:
        return sum(arr) / len(arr)
    return None

from pyspark.sql.functions import udf
from pyspark.sql.types import DoubleType

array_avg_func = udf(array_avg_udf, DoubleType())

# 重新执行练习3，使用 UDF
spark = SparkSession.builder.appName("Exercise3_UDF").getOrCreate()

df = spark.createDataFrame(complex_data, complex_schema)
df_with_date = df.withColumn("JoinDate", to_date(col("JoinDate"), "yyyy-MM-dd"))
df_with_array_ops = df_with_date.withColumn("AvgScore", array_avg_func(col("Scores")))

df_with_struct = df_with_array_ops.withColumn("City", col("Address.city"))
df_with_conditions = df_with_struct.withColumn(
    "PerformanceLevel",
    when(col("AvgScore") >= 90, "Excellent")
    .when((col("AvgScore") >= 80) & (col("AvgScore") < 90), "Good")
    .otherwise("Average")
)

df_final = df_with_conditions.withColumn("NameUpper", upper(col("Name")))
df_final.select(
    "Name", "JoinDate", "AvgScore", "City", "PerformanceLevel", "NameUpper"
).show(truncate=False)

spark.stop()
```

### 练习4：连接操作

**目标**: 掌握不同的连接操作

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *

# 创建 SparkSession
spark = SparkSession.builder.appName("Exercise4").getOrCreate()

# 创建订单表
orders_data = [
    (1, "Alice", 1, 25.50),
    (2, "Bob", 2, 30.00),
    (3, "Charlie", 1, 15.75),
    (4, "Diana", 3, 45.20),
    (5, "Eve", 2, 22.30)
]
orders_df = spark.createDataFrame(orders_data, ["OrderID", "Customer", "ProductID", "Amount"])

# 创建产品表
products_data = [
    (1, "Laptop", 1200.00),
    (2, "Mouse", 25.00),
    (3, "Keyboard", 75.00),
    (4, "Monitor", 300.00)  # 这个产品没有订单
]
products_df = spark.createDataFrame(products_data, ["ProductID", "ProductName", "Price"])

# 1. 内连接 - 显示有订单的产品
inner_join = orders_df.join(products_df, "ProductID", "inner")
print("内连接结果（有订单的产品）:")
inner_join.show()

# 2. 左连接 - 显示所有订单及对应产品信息
left_join = orders_df.join(products_df, "ProductID", "left")
print("左连接结果（所有订单）:")
left_join.show()

# 3. 右连接 - 显示所有产品及对应的订单信息
right_join = orders_df.join(products_df, "ProductID", "right")
print("右连接结果（所有产品）:")
right_join.show()

# 4. 全外连接 - 显示所有订单和产品
full_join = orders_df.join(products_df, "ProductID", "outer")
print("全外连接结果:")
full_join.show()

# 5. 复杂条件连接
# 假设我们要找出订单金额大于产品价格一半的订单
complex_join = orders_df.join(
    products_df,
    (orders_df.ProductID == products_df.ProductID) & 
    (orders_df.Amount > products_df.Price * 0.5),
    "inner"
)
print("复杂条件连接结果（订单金额 > 产品价格一半）:")
complex_join.show()

# 6. 计算每个客户的总消费
customer_spending = orders_df.groupBy("Customer").agg(
    sum("Amount").alias("TotalSpent"),
    count("*").alias("OrderCount")
)
print("客户消费统计:")
customer_spending.show()

spark.stop()
```

### 练习5：窗口函数

**目标**: 使用窗口函数进行复杂分析

```python
from pyspark.sql import SparkSession
from pyspark.sql.window import Window
from pyspark.sql.functions import *

# 创建 SparkSession
spark = SparkSession.builder.appName("Exercise5").getOrCreate()

# 创建销售数据
sales_data = [
    ("Alice", "North", 10000, "2021-01"),
    ("Alice", "North", 12000, "2021-02"),
    ("Bob", "South", 15000, "2021-01"),
    ("Bob", "South", 14000, "2021-02"),
    ("Charlie", "North", 8000, "2021-01"),
    ("Charlie", "North", 9000, "2021-02"),
    ("Diana", "West", 11000, "2021-01"),
    ("Diana", "West", 13000, "2021-02")
]
sales_df = spark.createDataFrame(sales_data, ["Salesperson", "Region", "Sales", "Month"])

# 定义窗口规范
# 按区域分区的窗口
region_window = Window.partitionBy("Region").orderBy(desc("Sales"))
# 按销售员分区的窗口
salesperson_window = Window.partitionBy("Salesperson").orderBy("Month")
# 全局窗口
global_window = Window.orderBy(desc("Sales"))

# 1. 计算每个区域的销售排名
sales_with_rank = sales_df.withColumn("RegionRank", rank().over(region_window))
sales_with_rank = sales_with_rank.withColumn("RegionDenseRank", dense_rank().over(region_window))
print("按区域排名的销售数据:")
sales_with_rank.select("Salesperson", "Region", "Sales", "RegionRank", "RegionDenseRank").show()

# 2. 计算每个销售员的上个月销售额（Lag 函数）
sales_with_lag = sales_df.withColumn("PrevMonthSales", lag("Sales", 1).over(salesperson_window))
print("包含上月销售额的数据:")
sales_with_lag.show()

# 3. 计算每个区域的累计销售额
cumulative_window = Window.partitionBy("Region").orderBy("Month").rowsBetween(Window.unboundedPreceding, 0)
sales_cumulative = sales_df.withColumn("CumulativeSales", sum("Sales").over(cumulative_window))
print("每个区域的累计销售额:")
sales_cumulative.show()

# 4. 计算每个区域的平均销售额
sales_with_avg = sales_df.withColumn("RegionAvg", avg("Sales").over(region_window))
sales_with_avg = sales_with_avg.withColumn("AboveAvg", col("Sales") > col("RegionAvg"))
print("显示是否高于区域平均销售额:")
sales_with_avg.select("Salesperson", "Region", "Sales", "RegionAvg", "AboveAvg").show()

# 5. 找出每个区域销售额最高的月份
max_sales_window = Window.partitionBy("Region").orderBy(desc("Sales"))
top_sales_by_region = sales_df.withColumn("RowNum", row_number().over(max_sales_window)) \
                              .filter(col("RowNum") == 1) \
                              .drop("RowNum")
print("每个区域销售额最高的月份:")
top_sales_by_region.show()

# 6. 计算移动平均（最近2个月的平均销售额）
moving_avg_window = Window.partitionBy("Salesperson").orderBy("Month").rowsBetween(-1, 0)
sales_with_moving_avg = sales_df.withColumn("MovingAvg", avg("Sales").over(moving_avg_window))
print("销售员的移动平均销售额:")
sales_with_moving_avg.show()

spark.stop()
```

## 高级练习

### 练习6：性能优化

**目标**: 实现性能优化技术

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.storagelevel import StorageLevel
import time

# 创建带有优化配置的 SparkSession
spark = SparkSession.builder \
    .appName("Exercise6_Performance") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .getOrCreate()

# 创建大型数据集
large_data = [(f"User{i}", f"Dept{i%50}", i%100, 40000 + (i%50)*1000) for i in range(500000)]
large_df = spark.createDataFrame(large_data, ["Name", "Department", "Age", "Salary"])

print(f"数据集大小: {large_df.count()} 行")
print(f"原始分区数: {large_df.rdd.getNumPartitions()}")

# 1. 测试不同分区策略的性能
def test_partitioning_strategy(df, strategy_name, repartition_func):
    start_time = time.time()
    if strategy_name == "Repartition":
        result_df = repartition_func(df)
    else:
        result_df = repartition_func(df)
    
    # 执行一个聚合操作来实际计算
    agg_result = result_df.groupBy("Department").agg(avg("Salary")).collect()
    end_time = time.time()
    
    print(f"{strategy_name} 策略 - 时间: {end_time-start_time:.2f}s, 分区数: {result_df.rdd.getNumPartitions()}")
    return result_df

# 测试原始分区
start_time = time.time()
original_agg = large_df.groupBy("Department").agg(avg("Salary")).collect()
original_time = time.time() - start_time
print(f"原始数据聚合时间: {original_time:.2f}s")

# 测试重新分区
repartitioned_df = large_df.repartition(20, "Department")
start_time = time.time()
repartitioned_agg = repartitioned_df.groupBy("Department").agg(avg("Salary")).collect()
repartitioned_time = time.time() - start_time
print(f"重新分区后聚合时间: {repartitioned_time:.2f}s, 分区数: {repartitioned_df.rdd.getNumPartitions()}")

# 测试合并分区
coalesced_df = large_df.coalesce(10)
start_time = time.time()
coalesced_agg = coalesced_df.groupBy("Department").agg(avg("Salary")).collect()
coalesced_time = time.time() - start_time
print(f"合并分区后聚合时间: {coalesced_time:.2f}s, 分区数: {coalesced_df.rdd.getNumPartitions()}")

# 2. 缓存策略比较
# 不缓存的情况
start_time = time.time()
result1 = large_df.filter(col("Salary") > 60000).count()
result2 = large_df.filter(col("Age") > 30).count()
no_cache_time = time.time() - start_time
print(f"无缓存重复操作时间: {no_cache_time:.2f}s")

# 使用缓存的情况
cached_df = large_df.cache()
start_time = time.time()
result1_cached = cached_df.filter(col("Salary") > 60000).count()
result2_cached = cached_df.filter(col("Age") > 30).count()
cache_time = time.time() - start_time
print(f"缓存后重复操作时间: {cache_time:.2f}s")

# 3. 广播连接优化
small_data = [(f"Dept{i}", f"Location_{i}") for i in range(50)]
small_df = spark.createDataFrame(small_data, ["Department", "Location"])

# 普通连接
start_time = time.time()
normal_join = large_df.join(small_df, "Department")
normal_count = normal_join.count()
normal_join_time = time.time() - start_time
print(f"普通连接时间: {normal_join_time:.2f}s")

# 广播连接
from pyspark.sql.functions import broadcast
start_time = time.time()
broadcast_join = large_df.join(broadcast(small_df), "Department")
broadcast_count = broadcast_join.count()
broadcast_join_time = time.time() - start_time
print(f"广播连接时间: {broadcast_join_time:.2f}s")

# 4. 谓词下推演示（概念性）
print("\n谓词下推概念演示:")
# 在实际读取文件时使用谓词下推
# df = spark.read.parquet("large_file.parquet").filter(col("Salary") > 50000)
# 过滤条件会下推到文件系统，只读取满足条件的数据

print(f"性能优化练习完成")
print(f"缓存效率提升: {no_cache_time/cache_time:.2f}x")
print(f"广播连接优化: {normal_join_time/broadcast_join_time:.2f}x")

spark.stop()
```

### 练习7：UDF 和复杂函数

**目标**: 创建和使用用户定义函数

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, col
from pyspark.sql.types import StringType, IntegerType, DoubleType, BooleanType, ArrayType
import re
import hashlib

# 创建 SparkSession
spark = SparkSession.builder.appName("Exercise7_UDF").getOrCreate()

# 创建示例数据
employee_data = [
    ("Alice Johnson", 25, "alice.johnson@company.com", [85, 90, 92], 70000.0),
    ("Bob Smith", 30, "bob.smith@company.com", [78, 82, 85], 80000.0),
    ("Charlie Brown", 35, "charlie.brown@company.com", [95, 90, 88], 95000.0),
    ("Diana Wilson", 28, "diana.wilson@company.com", [88, 92, 95], 75000.0),
    ("Eve Davis", 32, "eve.davis@company.com", [82, 87, 89], 85000.0)
]
employee_df = spark.createDataFrame(employee_data, 
                                  ["Name", "Age", "Email", "TestScores", "Salary"])

# 1. 基础 UDF：提取名字
def extract_first_name(full_name):
    if full_name:
        return full_name.split(" ")[0]
    return None

first_name_udf = udf(extract_first_name, StringType())
result1 = employee_df.withColumn("FirstName", first_name_udf(col("Name")))
print("提取名字的 UDF 结果:")
result1.select("Name", "FirstName").show()

# 2. 复杂 UDF：邮箱验证
def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email)) if email else False

email_validate_udf = udf(validate_email, BooleanType())
result2 = result1.withColumn("EmailValid", email_validate_udf(col("Email")))
print("邮箱验证 UDF 结果:")
result2.select("Email", "EmailValid").show()

# 3. 数组处理 UDF：计算平均分
def calculate_avg_score(scores):
    if scores and len(scores) > 0:
        return sum(scores) / len(scores)
    return None

avg_score_udf = udf(calculate_avg_score, DoubleType())
result3 = result2.withColumn("AverageScore", avg_score_udf(col("TestScores")))
print("计算平均分 UDF 结果:")
result3.select("Name", "TestScores", "AverageScore").show()

# 4. 复杂业务逻辑 UDF：计算绩效等级
def calculate_performance_level(avg_score, salary):
    if avg_score is None:
        return "Unknown"
    
    if avg_score >= 90 and salary > 80000:
        return "High Performer"
    elif avg_score >= 85:
        return "Good Performer"
    elif avg_score >= 80:
        return "Average Performer"
    else:
        return "Improvement Needed"

# 注意：多参数 UDF 需要接收单个参数，所以先创建组合列
from pyspark.sql.types import StructType, StructField
performance_udf = udf(lambda avg_score, salary: calculate_performance_level(avg_score, salary), StringType())
result4 = result3.withColumn("PerformanceLevel", performance_udf(col("AverageScore"), col("Salary")))
print("绩效等级 UDF 结果:")
result4.select("Name", "AverageScore", "Salary", "PerformanceLevel").show()

# 5. 使用 Pandas UDF 进行向量化操作（性能更好）
from pyspark.sql.functions import pandas_udf
import pandas as pd

@pandas_udf(returnType=DoubleType())
def calculate_bonus_udf(salaries: pd.Series) -> pd.Series:
    """向量化计算奖金，薪资的15%"""
    return salaries * 0.15

result5 = result4.withColumn("Bonus", calculate_bonus_udf(col("Salary")))
print("向量化奖金计算 UDF 结果:")
result5.select("Name", "Salary", "Bonus").show()

# 6. 加密 UDF：为敏感数据生成哈希值
def hash_sensitive_data(data):
    if data:
        return hashlib.md5(data.encode()).hexdigest()[:10]  # 取前10位
    return None

hash_udf = udf(hash_sensitive_data, StringType())
result6 = result5.withColumn("HashedEmail", hash_udf(col("Email")))
print("邮箱哈希 UDF 结果:")
result6.select("Email", "HashedEmail").show()

# 7. SQL 中使用 UDF
spark.udf.register("calc_avg_score", calculate_avg_score, DoubleType())
spark.udf.register("get_perf_level", lambda avg_score: 
                  "High" if avg_score >= 90 else 
                  "Medium" if avg_score >= 80 else "Low", StringType())

# 在 SQL 中使用 UDF
employee_df.createOrReplaceTempView("employees")
sql_result = spark.sql("""
    SELECT 
        Name,
        Email,
        calc_avg_score(TestScores) as AvgScore,
        get_perf_level(calc_avg_score(TestScores)) as PerfCategory
    FROM employees
    WHERE calc_avg_score(TestScores) > 85
""")

print("SQL 中使用 UDF 的结果:")
sql_result.show()

# 8. 复杂数据结构处理 UDF
def process_evaluation(scores, weights=None):
    """处理加权评分"""
    if not scores:
        return None
    
    if weights is None:
        weights = [1.0] * len(scores)  # 默认权重
    
    if len(scores) != len(weights):
        # 调整权重长度
        weights = weights[:len(scores)] + [1.0] * max(0, len(scores) - len(weights))
    
    weighted_sum = sum(s * w for s, w in zip(scores, weights))
    total_weight = sum(weights)
    
    return weighted_sum / total_weight if total_weight > 0 else None

eval_udf = udf(process_evaluation, DoubleType())
weights = [0.3, 0.3, 0.4]  # 不同考试的权重

# 注意：传递数组参数需要特殊处理
# 创建权重列
weighted_result = result6.withColumn("WeightedScore", 
                                   eval_udf(col("TestScores")))
print("加权评分处理结果:")
weighted_result.select("Name", "TestScores", "WeightedScore").show()

print("UDF 练习完成")

spark.stop()
```

## 专家级练习

### 练习8：大数据处理最佳实践

**目标**: 实现大数据处理的最佳实践

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
import time
import random

# 高性能配置
spark = SparkSession.builder \
    .appName("Exercise8_BestPractices") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .config("spark.sql.adaptive.skewJoin.enabled", "true") \
    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
    .getOrCreate()

# 1. 数据倾斜处理
print("1. 数据倾斜处理练习")

# 创建倾斜数据
def create_skewed_data():
    data = []
    # 80% 的数据集中在某个键上，模拟数据倾斜
    for i in range(400000):
        key = "common_key" if random.random() < 0.8 else f"key_{i%100}"
        value = random.randint(1, 100)
        data.append((key, value))
    return data

skewed_data = create_skewed_data()
skewed_df = spark.createDataFrame(skewed_data, ["key", "value"])

print(f"倾斜数据集大小: {skewed_df.count()} 行")
print(f"分区数: {skewed_df.rdd.getNumPartitions()}")

# 方法1: 使用盐析技术处理数据倾斜
def salted_skew_handling(df, skew_col, salt_range=10):
    # 为倾斜的键添加随机盐值
    df_with_salt = df.withColumn(
        "salt", 
        when(col(skew_col) == "common_key", (rand() * salt_range).cast(IntegerType()))
        .otherwise(lit(0))
    ).withColumn(
        "salted_key",
        when(col(skew_col) == "common_key", concat(col(skew_col), lit("_"), col("salt")))
        .otherwise(col(skew_col))
    )
    
    # 按加盐后的键分组
    salted_agg = df_with_salt.groupBy("salted_key").agg(
        avg("value").alias("avg_value"),
        sum("value").alias("sum_value"),
        count("*").alias("count")
    )
    
    # 提取原始键并聚合结果
    result = salted_agg.withColumn("original_key", split(col("salted_key"), "_")[0]) \
                      .groupBy("original_key").agg(
                          avg("avg_value").alias("final_avg"),
                          sum("sum_value").alias("final_sum"),
                          sum("count").alias("final_count")
                      )
    
    return result

# 执行盐析处理
start_time = time.time()
salted_result = salted_skew_handling(skewed_df, "key")
salted_count = salted_result.count()
salted_time = time.time() - start_time

print(f"盐析处理结果: {salted_count} 行，用时: {salted_time:.2f}s")

# 方法2: 拆分倾斜数据处理
def split_skew_handling(df, skew_col, threshold=1000000):
    # 统计每个键的记录数
    key_counts = df.groupBy(skew_col).count()
    
    # 分离倾斜键和普通键
    skewed_keys = key_counts.filter(col("count") > threshold).select(skew_col).collect()
    skewed_key_list = [row[0] for row in skewed_keys]
    
    if not skewed_key_list:
        return df.groupBy(skew_col).agg(
            avg("value").alias("avg_value"),
            count("*").alias("count")
        )
    
    # 处理倾斜键
    skewed_df_part = df.filter(col(skew_col).isin(skewed_key_list))
    regular_df_part = df.filter(~col(skew_col).isin(skewed_key_list))
    
    # 对倾斜部分重新分区
    skewed_processed = skewed_df_part.repartition(20, skew_col).groupBy(skew_col).agg(
        avg("value").alias("avg_value"),
        count("*").alias("count")
    )
    
    # 处理普通部分
    regular_processed = regular_df_part.groupBy(skew_col).agg(
        avg("value").alias("avg_value"),
        count("*").alias("count")
    )
    
    # 合并结果
    final_result = skewed_processed.union(regular_processed)
    
    return final_result

# 执行拆分处理
start_time = time.time()
split_result = split_skew_handling(skewed_df, "key", threshold=50000)
split_count = split_result.count()
split_time = time.time() - start_time

print(f"拆分处理结果: {split_count} 行，用时: {split_time:.2f}s")

# 2. 动态分区裁剪
print("\n2. 动态分区裁剪练习")

# 创建分区表
partitioned_data = [(f"User{i}", i%12, i%30, 30000 + (i%100)*1000) for i in range(100000)]
partitioned_df = spark.createDataFrame(partitioned_data, ["Name", "Month", "Day", "Salary"])

# 按月和日分区写入
partitioned_df.write \
    .mode("overwrite") \
    .partitionBy("Month", "Day") \
    .parquet("exercise_data/partitioned_data")

# 读取特定分区（动态分区裁剪）
filtered_df = spark.read.parquet("exercise_data/partitioned_data").filter(col("Month") == 6)
print(f"过滤后数据量: {filtered_df.count()}")

# 3. 高级缓存策略
print("\n3. 高级缓存策略练习")

from pyspark.storagelevel import StorageLevel

# 创建不同特征的数据集
hot_data = partitioned_df.filter(col("Salary") > 80000)  # 热数据：频繁访问
cold_data = partitioned_df.filter(col("Salary") < 40000)  # 冷数据：很少访问

# 为不同类型的数据应用不同的缓存策略
hot_data.persist(StorageLevel.MEMORY_AND_DISK_SER_2)  # 双副本，序列化存储
cold_data.persist(StorageLevel.DISK_ONLY)  # 仅磁盘存储

# 触发缓存
hot_count = hot_data.count()
cold_count = cold_data.count()

print(f"热数据缓存: {hot_count} 行")
print(f"冷数据缓存: {cold_count} 行")

# 多次访问热数据（性能应该很好）
start_time = time.time()
for _ in range(5):
    hot_data.filter(col("Day") > 15).count()
hot_access_time = time.time() - start_time
print(f"热数据5次访问时间: {hot_access_time:.2f}s")

# 访问冷数据
start_time = time.time()
for _ in range(2):
    cold_data.filter(col("Day") < 5).count()
cold_access_time = time.time() - start_time
print(f"冷数据2次访问时间: {cold_access_time:.2f}s")

# 4. 自定义序列化和压缩
print("\n4. 数据压缩和序列化练习")

# 使用列式存储和压缩
partitioned_df.write \
    .mode("overwrite") \
    .option("compression", "snappy") \
    .parquet("exercise_data/compressed_data")

compressed_df = spark.read.parquet("exercise_data/compressed_data")
print(f"压缩数据加载: {compressed_df.count()} 行")

# 5. 性能监控和分析
print("\n5. 性能监控练习")

def performance_analysis(df, operation_name):
    """性能分析函数"""
    print(f"\n分析操作: {operation_name}")
    
    # 获取执行计划
    df.explain()
    
    # 执行操作
    start_time = time.time()
    result = df.groupBy("Month").agg(
        avg("Salary").alias("AvgSalary"),
        count("*").alias("Count")
    ).collect()
    end_time = time.time()
    
    print(f"操作时间: {end_time - start_time:.2f}s")
    print(f"结果行数: {len(result)}")
    
    return len(result)

# 分析不同操作的性能
normal_analysis = performance_analysis(partitioned_df, "普通聚合")
repartitioned_analysis = performance_analysis(
    partitioned_df.repartition(12, "Month"), 
    "重分区聚合"
)

print(f"\n大数据处理最佳实践练习完成")
print(f"数据倾斜处理 - 盐析方法: {salted_time:.2f}s, 拆分方法: {split_time:.2f}s")

# 清理
hot_data.unpersist()
cold_data.unpersist()

spark.stop()
```

### 练习9：机器学习流水线

**目标**: 构建完整的机器学习流水线

```python
from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler, StringIndexer, OneHotEncoder, StandardScaler, PCA
from pyspark.ml.classification import LogisticRegression, RandomForestClassifier, GBTClassifier
from pyspark.ml.regression import LinearRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator, MulticlassClassificationEvaluator, RegressionEvaluator
from pyspark.ml.tuning import CrossValidator, ParamGridBuilder
from pyspark.ml.clustering import KMeans
import numpy as np
import random

spark = SparkSession.builder.appName("Exercise9_ML_Pipeline").getOrCreate()

# 1. 生成模拟数据集
print("1. 生成模拟数据集")

# 创建客户数据集，预测是否会流失
def generate_customer_data(n_samples=10000):
    data = []
    for i in range(n_samples):
        age = random.randint(18, 80)
        income = random.randint(20000, 200000)
        years_as_customer = random.randint(0, 30)
        num_products = random.randint(1, 5)
        credit_score = random.randint(300, 850)
        satisfaction_score = random.randint(1, 10)
        
        # 基于特征计算流失概率
        churn_probability = (
            0.1 +  # 基础概率
            (80 - age) / 200 if age < 50 else 0 +  # 年纪轻可能流失
            (700 - credit_score) / 1000 if credit_score < 650 else 0 +  # 信用差可能流失
            (5 - satisfaction_score) / 20 if satisfaction_score < 5 else 0 +  # 满意度低可能流失
            (2 - num_products) / 20 if num_products < 2 else 0  # 产品少可能流失
        )
        
        churn = 1 if random.random() < churn_probability else 0
        data.append((age, income, years_as_customer, num_products, credit_score, satisfaction_score, float(churn)))
    
    return data

# 生成数据
customer_data = generate_customer_data(10000)
customer_df = spark.createDataFrame(customer_data, 
                                  ["Age", "Income", "YearsAsCustomer", "NumProducts", "CreditScore", "Satisfaction", "Churn"])

print(f"生成了 {customer_df.count()} 条客户数据")

# 2. 特征工程
print("\n2. 特征工程")

# 创建分箱特征
customer_df = customer_df.withColumn("AgeGroup", 
                                   when(col("Age") < 30, "Young")
                                   .when(col("Age") < 50, "Middle")
                                   .otherwise("Senior"))

customer_df = customer_df.withColumn("IncomeLevel",
                                    when(col("Income") < 50000, "Low")
                                    .when(col("Income") < 100000, "Medium")
                                    .otherwise("High"))

# 特征索引化
string_indexer1 = StringIndexer(inputCol="AgeGroup", outputCol="AgeGroupIndex")
string_indexer2 = StringIndexer(inputCol="IncomeLevel", outputCol="IncomeLevelIndex")

# 特征编码
onehot_encoder1 = OneHotEncoder(inputCol="AgeGroupIndex", outputCol="AgeGroupVec")
onehot_encoder2 = OneHotEncoder(inputCol="IncomeLevelIndex", outputCol="IncomeLevelVec")

# 特征向量化
assembler = VectorAssembler(
    inputCols=["Age", "Income", "YearsAsCustomer", "NumProducts", "CreditScore", "Satisfaction", 
               "AgeGroupVec", "IncomeLevelVec"],
    outputCol="Features"
)

# 特征标准化
scaler = StandardScaler(inputCol="Features", outputCol="ScaledFeatures")

# 3. 构建机器学习流水线
print("\n3. 构建机器学习流水线")

# 创建分类器
lr = LogisticRegression(
    featuresCol="ScaledFeatures",
    labelCol="Churn",
    maxIter=100
)

# 构建完整流水线
pipeline = Pipeline(stages=[
    string_indexer1,
    string_indexer2,
    onehot_encoder1,
    onehot_encoder2,
    assembler,
    scaler,
    lr
])

# 分割数据
train_df, test_df = customer_df.randomSplit([0.8, 0.2], seed=42)
print(f"训练集: {train_df.count()} 行，测试集: {test_df.count()} 行")

# 4. 训练模型
print("\n4. 训练和评估模型")

# 训练流水线模型
start_time = time.time()
pipeline_model = pipeline.fit(train_df)
training_time = time.time() - start_time

print(f"模型训练完成，用时: {training_time:.2f}s")

# 进行预测
predictions = pipeline_model.transform(test_df)

# 5. 模型评估
print("\n5. 模型评估")

# 二分类评估
binary_evaluator = BinaryClassificationEvaluator(
    labelCol="Churn",
    rawPredictionCol="rawPrediction",
    metricName="areaUnderROC"
)

auc = binary_evaluator.evaluate(predictions)
print(f"模型 AUC: {auc:.4f}")

multi_evaluator = MulticlassClassificationEvaluator(
    labelCol="Churn",
    predictionCol="prediction",
    metricName="accuracy"
)

accuracy = multi_evaluator.evaluate(predictions)
print(f"模型准确率: {accuracy:.4f}")

# 6. 尝试不同的分类算法
print("\n6. 比较不同分类算法")

classifiers = [
    ("Logistic Regression", LogisticRegression(featuresCol="ScaledFeatures", labelCol="Churn")),
    ("Random Forest", RandomForestClassifier(featuresCol="ScaledFeatures", labelCol="Churn", numTrees=100)),
    # ("Gradient Boosted Tree", GBTClassifier(featuresCol="ScaledFeatures", labelCol="Churn", maxIter=10))  # GBT 不支持多分类
]

results = []
for name, classifier in classifiers:
    # 创建包含分类器的流水线
    simple_pipeline = Pipeline(stages=[
        string_indexer1, string_indexer2, onehot_encoder1, onehot_encoder2, assembler, scaler, classifier
    ])
    
    # 训练模型
    model = simple_pipeline.fit(train_df)
    # 预测
    pred = model.transform(test_df)
    # 评估
    auc_score = binary_evaluator.evaluate(pred)
    acc_score = multi_evaluator.evaluate(pred)
    
    results.append((name, auc_score, acc_score))
    print(f"{name} - AUC: {auc_score:.4f}, Accuracy: {acc_score:.4f}")

# 7. 特征重要性分析
print("\n7. 特征重要性分析")

# 重新训练逻辑回归以获取系数
lr_model = LogisticRegression(featuresCol="ScaledFeatures", labelCol="Churn").fit(
    scaler.fit(assembler.transform(
        onehot_encoder2.transform(
            onehot_encoder1.transform(
                string_indexer2.transform(
                    string_indexer1.transform(train_df)
                )
            )
        )
    )).select("ScaledFeatures", "Churn")
)

if hasattr(lr_model, 'coefficients'):
    print("逻辑回归特征系数:")
    print(lr_model.coefficients)

# 8. 超参数调优
print("\n8. 超参数调优")

# 为随机森林创建参数网格
rf = RandomForestClassifier(featuresCol="ScaledFeatures", labelCol="Churn")
param_grid = ParamGridBuilder() \
    .addGrid(rf.numTrees, [50, 100, 200]) \
    .addGrid(rf.maxDepth, [5, 10, 15]) \
    .build()

crossval = CrossValidator(
    estimator=rf,
    estimatorParamMaps=param_grid,
    evaluator=binary_evaluator,
    numFolds=3  # 使用较少的折数以节省时间
)

# 执行交叉验证
start_time = time.time()
cv_model = crossval.fit(
    scaler.fit(assembler.transform(
        onehot_encoder2.transform(
            onehot_encoder1.transform(
                string_indexer2.transform(
                    string_indexer1.transform(train_df)
                )
            )
        )
    )).select("ScaledFeatures", "Churn")
)
tuning_time = time.time() - start_time

# 使用最佳模型预测
cv_predictions = cv_model.transform(
    scaler.transform(assembler.transform(
        onehot_encoder2.transform(
            onehot_encoder1.transform(
                string_indexer2.transform(
                    string_indexer1.transform(test_df)
                )
            )
        )
    )).select("ScaledFeatures", "Churn")
)

cv_auc = binary_evaluator.evaluate(cv_predictions)
print(f"交叉验证最佳模型 AUC: {cv_auc:.4f}")
print(f"超参数调优用时: {tuning_time:.2f}s")

# 9. 无监督学习 - KMeans 聚类
print("\n9. 无监督学习：KMeans 聚类")

# 选择数值特征进行聚类
clustering_features = ["Age", "Income", "CreditScore", "Satisfaction"]
clustering_assembler = VectorAssembler(inputCols=clustering_features, outputCol="ClusterFeatures")
clustering_data = clustering_assembler.transform(customer_df)

# 应用标准化
clustering_scaler = StandardScaler(inputCol="ClusterFeatures", outputCol="ScaledClusterFeatures")
scaled_clustering_data = clustering_scaler.fit(clustering_data).transform(clustering_data)

# 进行 KMeans 聚类 (k=3)
kmeans = KMeans(featuresCol="ScaledClusterFeatures", predictionCol="Cluster", k=3)
kmeans_model = kmeans.fit(scaled_clustering_data)

# 聚类预测
clustered_data = kmeans_model.transform(scaled_clustering_data)

# 分析聚类结果
cluster_summary = clustered_data.groupBy("Cluster").agg(
    avg("Age").alias("AvgAge"),
    avg("Income").alias("AvgIncome"),
    avg("CreditScore").alias("AvgCreditScore"),
    avg("Satisfaction").alias("AvgSatisfaction"),
    count("*").alias("Count")
)

print("聚类结果分析:")
cluster_summary.show()

print(f"\n机器学习流水线练习完成")

spark.stop()
```

## 综合项目

### 项目：电商数据分析系统

**目标**: 结合所有学到的知识，构建一个完整的电商数据分析系统

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.regression import RandomForestRegressor
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.ml.clustering import KMeans
from pyspark.ml.clustering import BisectingKMeans
import time
import random

# 创建优化的 SparkSession
spark = SparkSession.builder \
    .appName("E-commerce Analytics System") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .getOrCreate()

print("=== 电商数据分析系统 ===")

# 1. 生成模拟电商数据
print("1. 生成电商交易数据...")

def generate_ecommerce_data(n_transactions=50000):
    """生成电商交易数据"""
    data = []
    products = ["Laptop", "Phone", "Tablet", "Headphones", "Watch", "Camera", "Speaker", "Monitor"]
    categories = ["Electronics", "Computers", "Mobile", "Audio", "Wearables", "Photography"]
    
    for i in range(n_transactions):
        product = random.choice(products)
        category = random.choice(categories)
        quantity = random.randint(1, 5)
        unit_price = random.uniform(50, 2000)
        discount = random.uniform(0, 0.3)  # 最多30%折扣
        customer_age = random.randint(18, 70)
        customer_satisfaction = random.randint(1, 10)
        shipping_days = random.randint(1, 14)
        season = random.choice(["Spring", "Summer", "Fall", "Winter"])
        
        total_amount = quantity * unit_price * (1 - discount)
        profit = total_amount * random.uniform(0.05, 0.25)  # 5-25%利润率
        
        data.append((
            f"CUST_{i%5000}",  # 5000个不同客户
            product, category, quantity, unit_price, discount, 
            total_amount, profit, customer_age, customer_satisfaction,
            shipping_days, season
        ))
    
    return data

ecommerce_data = generate_ecommerce_data(50000)
ecommerce_schema = StructType([
    StructField("CustomerID", StringType(), True),
    StructField("Product", StringType(), True),
    StructField("Category", StringType(), True),
    StructField("Quantity", IntegerType(), True),
    StructField("UnitPrice", DoubleType(), True),
    StructField("Discount", DoubleType(), True),
    StructField("TotalAmount", DoubleType(), True),
    StructField("Profit", DoubleType(), True),
    StructField("CustomerAge", IntegerType(), True),
    StructField("Satisfaction", IntegerType(), True),
    StructField("ShippingDays", IntegerType(), True),
    StructField("Season", StringType(), True)
])

ecommerce_df = spark.createDataFrame(ecommerce_data, ecommerce_schema)
print(f"生成了 {ecommerce_df.count()} 笔交易记录")

# 2. 数据预处理和探索性分析
print("\n2. 数据预处理和探索分析...")

# 缓存数据以提高后续操作性能
ecommerce_df.cache()

# 基本统计信息
print("交易金额统计:")
ecommerce_df.select("TotalAmount", "Profit").describe().show()

# 各品类销售情况
category_sales = ecommerce_df.groupBy("Category").agg(
    sum("TotalAmount").alias("TotalSales"),
    avg("TotalAmount").alias("AvgOrderValue"),
    count("*").alias("TransactionCount"),
    avg("Profit").alias("AvgProfit")
).orderBy(desc("TotalSales"))

print("各品类销售情况:")
category_sales.show()

# 客户年龄段分析
age_grouped = ecommerce_df.withColumn(
    "AgeGroup",
    when(col("CustomerAge") < 30, "Young (18-29)")
    .when(col("CustomerAge") < 50, "Middle (30-49)")
    .when(col("CustomerAge") < 65, "Mature (50-64)")
    .otherwise("Senior (65+)")
).groupBy("AgeGroup").agg(
    avg("TotalAmount").alias("AvgSpending"),
    avg("Satisfaction").alias("AvgSatisfaction"),
    count("*").alias("TransactionCount")
)

print("客户年龄段分析:")
age_grouped.show()

# 3. 高级分析 - 客户细分
print("\n3. 客户细分分析...")

# 准备聚类特征
customer_features = ecommerce_df.groupBy("CustomerID").agg(
    sum("TotalAmount").alias("TotalSpending"),
    avg("TotalAmount").alias("AvgOrderValue"),
    count("*").alias("TransactionCount"),
    avg("Satisfaction").alias("AvgSatisfaction"),
    avg("ShippingDays").alias("AvgShippingDays"),
    avg("Discount").alias("AvgDiscount")
)

# 过滤掉没有足够交易的客户
customer_features = customer_features.filter(col("TransactionCount") >= 2)

# 选择数值特征进行聚类
clustering_cols = ["TotalSpending", "AvgOrderValue", "TransactionCount", "AvgSatisfaction"]
clustering_assembler = VectorAssembler(inputCols=clustering_cols, outputCol="ClusteringFeatures")
clustering_data = clustering_assembler.transform(customer_features)

# 标准化特征
scaler = StandardScaler(inputCol="ClusteringFeatures", outputCol="ScaledFeatures")
scaled_data = scaler.fit(clustering_data).transform(clustering_data)

# 使用二分 KMeans 进行客户细分 (k=4)
bkmeans = BisectingKMeans(featuresCol="ScaledFeatures", predictionCol="CustomerSegment", k=4)
bkmeans_model = bkmeans.fit(scaled_data)
segmented_customers = bkmeans_model.transform(scaled_data)

# 分析客户细分结果
segment_analysis = segmented_customers.groupBy("CustomerSegment").agg(
    avg("TotalSpending").alias("AvgSpending"),
    avg("AvgOrderValue").alias("AvgOrderValue"),
    avg("TransactionCount").alias("AvgTransactions"),
    avg("AvgSatisfaction").alias("AvgSatisfaction")
).orderBy("CustomerSegment")

print("客户细分分析:")
segment_analysis.show()

# 4. 预测分析 - 预测利润
print("\n4. 利润预测模型...")

# 准备预测特征
prediction_features = ecommerce_df.withColumn(
    "IsHighValue", 
    when(col("TotalAmount") > 200, 1).otherwise(0)
).withColumn(
    "PriceCategory",
    when(col("UnitPrice") < 200, "Low")
    .when(col("UnitPrice") < 800, "Medium")
    .otherwise("High")
)

# 特征工程
prediction_cols = [
    "Quantity", "UnitPrice", "Discount", "CustomerAge", 
    "Satisfaction", "ShippingDays", "IsHighValue"
]

# 索引分类特征
string_indexer = StringIndexer(inputCol="PriceCategory", outputCol="PriceCategoryIndex")
indexed_df = string_indexer.fit(prediction_features).transform(prediction_features)

# 特征向量化
assembler = VectorAssembler(
    inputCols=prediction_cols + ["PriceCategoryIndex"],
    outputCol="PredictionFeatures"
)
assembled_df = assembler.transform(indexed_df)

# 分割数据
train_pred, test_pred = assembled_df.randomSplit([0.8, 0.2], seed=42)

# 构建随机森林回归模型
rf_regressor = RandomForestRegressor(
    featuresCol="PredictionFeatures",
    labelCol="Profit",
    numTrees=100,
    maxDepth=10
)

# 训练模型
start_time = time.time()
rf_model = rf_regressor.fit(train_pred)
training_time = time.time() - start_time

print(f"利润预测模型训练完成，用时: {training_time:.2f}s")

# 进行预测
predictions = rf_model.transform(test_pred)

# 评估模型
evaluator_rmse = RegressionEvaluator(
    labelCol="Profit",
    predictionCol="prediction",
    metricName="rmse"
)
evaluator_r2 = RegressionEvaluator(
    labelCol="Profit",
    predictionCol="prediction",
    metricName="r2"
)

rmse = evaluator_rmse.evaluate(predictions)
r2 = evaluator_r2.evaluate(predictions)

print(f"利润预测模型 - RMSE: {rmse:.2f}, R²: {r2:.4f}")

# 5. 实时分析模拟 - 窗口计算
print("\n5. 时段销售趋势分析...")

# 添加时间戳（模拟时间序列数据）
ecommerce_with_time = ecommerce_df.withColumn(
    "Timestamp",
    current_timestamp() - expr("rand() * 86400 * 30")  # 过去30天的随机时间
)

# 按小时窗口分析销售趋势
from pyspark.sql.window import Window

hourly_window = Window.partitionBy(hour(col("Timestamp"))).orderBy(desc("TotalAmount"))
hourly_trends = ecommerce_with_time.withColumn("Hour", hour(col("Timestamp"))).groupBy("Hour").agg(
    sum("TotalAmount").alias("HourlySales"),
    avg("TotalAmount").alias("AvgOrderValue"),
    count("*").alias("TransactionCount")
).orderBy("Hour")

print("小时销售趋势:")
hourly_trends.show(24)  # 显示24小时

# 6. 报告生成
print("\n6. 综合分析报告...")

# 主要指标
total_revenue = ecommerce_df.agg(sum("TotalAmount")).collect()[0][0]
total_profit = ecommerce_df.agg(sum("Profit")).collect()[0][0]
avg_order_value = ecommerce_df.agg(avg("TotalAmount")).collect()[0][0]
total_transactions = ecommerce_df.count()

print("=== 电商数据分析报告 ===")
print(f"总营收: ${total_revenue:,.2f}")
print(f"总利润: ${total_profit:,.2f}")
print(f"平均订单价值: ${avg_order_value:.2f}")
print(f"总交易数: {total_transactions:,}")
print(f"利润率: {(total_profit/total_revenue)*100:.2f}%")

# 最佳表现品类
top_category = category_sales.orderBy(desc("TotalSales")).first()
print(f"最佳表现品类: {top_category['Category']} (营收: ${top_category['TotalSales']:.2f})")

# 客户细分价值
segment_value = segmented_customers.groupBy("CustomerSegment").agg(
    sum("TotalSpending").alias("TotalValue")
).orderBy(desc("TotalValue")).collect()

print("客户细分价值 (前3):")
for i, row in enumerate(segment_value[:3]):
    print(f"  细分 {row['CustomerSegment']}: ${row['TotalValue']:,.2f}")

print("\n电商数据分析系统执行完成！")

# 释放缓存
ecommerce_df.unpersist()

spark.stop()
```

这些练习从基础操作到高级应用，循序渐进地帮助您掌握 PySpark 的各种技能。每个练习都有明确的目标和实际的代码示例，让您能够在实践中学习和掌握 PySpark。