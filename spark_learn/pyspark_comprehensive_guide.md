# PySpark 从入门到精通：完整学习指南

## 目录
1. [PySpark 简介](#pyspark-简介)
2. [环境搭建](#环境搭建)
3. [基础篇 - 入门](#基础篇---入门)
4. [进阶篇 - 中级](#进阶篇---中级)
5. [高级篇 - 专家](#高级篇---专家)
6. [专家篇 - 大神](#专家篇---大神)

## PySpark 简介

PySpark 是 Apache Spark 的 Python API，它允许使用 Python 语言来执行大数据处理任务。Spark 提供了一个快速、通用、可扩展的大数据处理引擎。

### PySpark 的优势
- 内存计算，处理速度快
- 支持多种编程语言
- 容错性强
- 易于使用
- 与 Hadoop 生态系统集成良好

## 环境搭建

### 安装 PySpark
```bash
pip install pyspark
```

### 创建 SparkSession（PySpark 2.0+ 的入口点）
```python
from pyspark.sql import SparkSession

# 创建 SparkSession
spark = SparkSession.builder \
    .appName("PySpark Learning") \
    .config("spark.some.config.option", "some-value") \
    .getOrCreate()
```

### 基础操作示例
```python
# 创建 SparkSession
from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("Basic Example") \
    .getOrCreate()

# 创建简单的 DataFrame
data = [("Alice", 25), ("Bob", 30), ("Charlie", 35)]
columns = ["Name", "Age"]
df = spark.createDataFrame(data, columns)

# 显示 DataFrame
df.show()

# 停止 SparkSession
spark.stop()
```

## 基础篇 - 入门

### 1. 创建 DataFrame

```python
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType

spark = SparkSession.builder.appName("Basic DataFrame").getOrCreate()

# 方法1：从数据列表创建
data = [
    ("Alice", 25, "Engineer"),
    ("Bob", 30, "Manager"),
    ("Charlie", 35, "Analyst")
]
columns = ["Name", "Age", "Job"]
df1 = spark.createDataFrame(data, columns)

# 方法2：从字典列表创建
data_dict = [
    {"Name": "Alice", "Age": 25, "Job": "Engineer"},
    {"Name": "Bob", "Age": 30, "Job": "Manager"},
    {"Name": "Charlie", "Age": 35, "Job": "Analyst"}
]
df2 = spark.createDataFrame(data_dict)

# 方法3：使用结构化模式
schema = StructType([
    StructField("Name", StringType(), True),
    StructField("Age", IntegerType(), True),
    StructField("Job", StringType(), True)
])
df3 = spark.createDataFrame(data, schema)

df1.show()
spark.stop()
```

### 2. DataFrame 基本操作

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, desc

spark = SparkSession.builder.appName("Basic Operations").getOrCreate()

# 创建示例数据
data = [
    ("Alice", 25, "Engineer", 70000),
    ("Bob", 30, "Manager", 90000),
    ("Charlie", 35, "Analyst", 65000),
    ("Diana", 28, "Engineer", 75000),
    ("Eve", 32, "Manager", 85000)
]
columns = ["Name", "Age", "Job", "Salary"]
df = spark.createDataFrame(data, columns)

# 显示 DataFrame
df.show()

# 显示 DataFrame 模式
df.printSchema()

# 选择特定列
df.select("Name", "Age").show()

# 过滤数据
df.filter(df.Age > 30).show()

# 按列排序
df.orderBy(desc("Salary")).show()

# 添加新列
df_with_bonus = df.withColumn("Bonus", col("Salary") * 0.1)
df_with_bonus.show()

# 重命名列
df_renamed = df.withColumnRenamed("Job", "Position")
df_renamed.show()

# 统计信息
df.describe().show()

spark.stop()
```

### 3. 基础聚合操作

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, sum, min, max, count

spark = SparkSession.builder.appName("Basic Aggregations").getOrCreate()

# 创建示例数据
data = [
    ("Alice", "Sales", 25, 70000),
    ("Bob", "Sales", 30, 75000),
    ("Charlie", "Engineering", 35, 90000),
    ("Diana", "Engineering", 28, 85000),
    ("Eve", "Marketing", 32, 65000),
    ("Frank", "Sales", 29, 60000)
]
columns = ["Name", "Department", "Age", "Salary"]
df = spark.createDataFrame(data, columns)

# 基础聚合
print("平均薪资:")
df.select(avg("Salary")).show()

print("总薪资:")
df.select(sum("Salary")).show()

print("最高薪资:")
df.select(max("Salary")).show()

print("最低薪资:")
df.select(min("Salary")).show()

print("员工总数:")
df.select(count("*")).show()

# 分组聚合
print("各部门平均薪资:")
df.groupBy("Department").agg(avg("Salary")).show()

print("各部门员工数:")
df.groupBy("Department").count().show()

print("各部门平均年龄和平均薪资:")
df.groupBy("Department").agg(
    avg("Age").alias("Avg_Age"),
    avg("Salary").alias("Avg_Salary")
).show()

spark.stop()
```

## 进阶篇 - 中级

### 1. 高级 DataFrame 操作

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *

spark = SparkSession.builder.appName("Advanced DataFrame Operations").getOrCreate()

# 创建示例数据
data = [
    ("Alice", "Sales", "2021-01-15", 70000, [80, 85, 90]),
    ("Bob", "Sales", "2021-02-20", 75000, [75, 80, 85]),
    ("Charlie", "Engineering", "2020-12-10", 90000, [95, 90, 92]),
    ("Diana", "Engineering", "2021-03-05", 85000, [88, 92, 87])
]
schema = StructType([
    StructField("Name", StringType(), True),
    StructField("Department", StringType(), True),
    StructField("JoinDate", StringType(), True),
    StructField("Salary", IntegerType(), True),
    StructField("Scores", ArrayType(IntegerType()), True)
])
df = spark.createDataFrame(data, schema)

# 日期处理
df_with_date = df.withColumn("JoinDate", to_date(col("JoinDate"), "yyyy-MM-dd"))
df_with_date = df_with_date.withColumn("Month", month(col("JoinDate")))
df_with_date = df_with_date.withColumn("Year", year(col("JoinDate")))

print("处理后数据:")
df_with_date.show()

# 数组操作
df_with_array_ops = df_with_date.withColumn("MaxScore", array_max(col("Scores")))
df_with_array_ops = df_with_array_ops.withColumn("MinScore", array_min(col("Scores")))
df_with_array_ops = df_with_array_ops.withColumn("ArraySize", size(col("Scores")))

print("数组操作结果:")
df_with_array_ops.select("Name", "Scores", "MaxScore", "MinScore", "ArraySize").show()

# 字符串操作
df_with_string_ops = df_with_array_ops.withColumn("NameUpper", upper(col("Name")))
df_with_string_ops = df_with_string_ops.withColumn("DeptLength", length(col("Department")))

print("字符串操作结果:")
df_with_string_ops.select("Name", "NameUpper", "Department", "DeptLength").show()

# 条件操作
df_with_conditions = df_with_string_ops.withColumn(
    "SalaryLevel",
    when(col("Salary") > 80000, "High")
    .when((col("Salary") > 65000) & (col("Salary") <= 80000), "Medium")
    .otherwise("Low")
)

print("薪资级别分类:")
df_with_conditions.select("Name", "Salary", "SalaryLevel").show()

spark.stop()
```

### 2. 连接操作

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *

spark = SparkSession.builder.appName("Join Operations").getOrCreate()

# 创建员工表
employees_data = [
    (1, "Alice", "Sales", 70000),
    (2, "Bob", "Sales", 75000),
    (3, "Charlie", "Engineering", 90000),
    (4, "Diana", "Engineering", 85000),
    (5, "Eve", "Marketing", 65000)
]
employees_schema = ["EmpID", "Name", "Department", "Salary"]
employees_df = spark.createDataFrame(employees_data, employees_schema)

# 创建部门表
departments_data = [
    ("Sales", "New York", 5),
    ("Engineering", "San Francisco", 3),
    ("Marketing", "Chicago", 2),
    ("HR", "Boston", 1)  # 注意：HR部门没有员工
]
departments_schema = ["Department", "Location", "NumEmployees"]
departments_df = spark.createDataFrame(departments_data, departments_schema)

# 内连接 (Inner Join)
inner_join = employees_df.join(departments_df, "Department", "inner")
print("内连接结果:")
inner_join.show()

# 左连接 (Left Join)
left_join = employees_df.join(departments_df, "Department", "left")
print("左连接结果:")
left_join.show()

# 右连接 (Right Join)
right_join = employees_df.join(departments_df, "Department", "right")
print("右连接结果:")
right_join.show()

# 全外连接 (Full Outer Join)
full_join = employees_df.join(departments_df, "Department", "outer")
print("全外连接结果:")
full_join.show()

# 左反连接 (Left Anti Join)
# 找出不在部门表中的员工部门（这个例子中没有）
left_anti = employees_df.join(departments_df, "Department", "left_anti")
print("左反连接结果（此例中无结果）:")
left_anti.show()

# 使用条件的复杂连接
employees_with_bonus = employees_df.withColumn("Bonus", col("Salary") * 0.1)
complex_join = employees_with_bonus.join(
    departments_df, 
    (employees_with_bonus.Department == departments_df.Department) & 
    (col("Salary") > 70000),
    "inner"
)
print("复杂条件连接结果（薪资>70000）:")
complex_join.show()

spark.stop()
```

### 3. 窗口函数

```python
from pyspark.sql import SparkSession
from pyspark.sql.window import Window
from pyspark.sql.functions import *

spark = SparkSession.builder.appName("Window Functions").getOrCreate()

# 创建销售数据
sales_data = [
    ("Alice", "Sales", 2021, 10000),
    ("Alice", "Sales", 2022, 12000),
    ("Bob", "Sales", 2021, 15000),
    ("Bob", "Sales", 2022, 14000),
    ("Charlie", "Engineering", 2021, 8000),
    ("Charlie", "Engineering", 2022, 9000),
    ("Diana", "Engineering", 2021, 11000),
    ("Diana", "Engineering", 2022, 13000)
]
sales_schema = ["Name", "Department", "Year", "SalesAmount"]
sales_df = spark.createDataFrame(sales_data, sales_schema)

# 定义窗口规范
# 按部门分区的窗口
dept_window = Window.partitionBy("Department").orderBy("SalesAmount")
# 全局排序的窗口
global_window = Window.orderBy(desc("SalesAmount"))
# 按部门分区，按年份排序的窗口
year_window = Window.partitionBy("Department").orderBy("Year")

# 排名函数
sales_with_ranking = sales_df.withColumn("Rank", rank().over(dept_window)) \
                           .withColumn("DenseRank", dense_rank().over(dept_window)) \
                           .withColumn("RowNumber", row_number().over(dept_window)) \
                           .withColumn("GlobalRank", rank().over(global_window)) \
                           .withColumn("LagSales", lag("SalesAmount", 1).over(year_window)) \
                           .withColumn("LeadSales", lead("SalesAmount", 1).over(year_window)) \
                           .withColumn("AvgDeptSales", avg("SalesAmount").over(dept_window)) \
                           .withColumn("SumDeptSales", sum("SalesAmount").over(dept_window))

print("包含排名的销售数据:")
sales_with_ranking.show()

# 计算每部门的累计销售额
cumulative_window = Window.partitionBy("Department").orderBy("Year").rowsBetween(Window.unboundedPreceding, 0)
sales_cumulative = sales_df.withColumn("CumulativeSales", sum("SalesAmount").over(cumulative_window))
print("每部门累计销售额:")
sales_cumulative.show()

# 计算每个部门的最高销售额及其持有者
max_sales_window = Window.partitionBy("Department").orderBy(desc("SalesAmount"))
top_per_dept = sales_df.withColumn("Rank", row_number().over(max_sales_window)) \
                      .filter(col("Rank") == 1) \
                      .drop("Rank")
print("每个部门销售额最高的年份:")
top_per_dept.show()

spark.stop()
```

## 高级篇 - 专家

### 1. 数据源操作

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
import os

spark = SparkSession.builder.appName("Data Source Operations").getOrCreate()

# 创建一些示例数据用于演示
data = [
    ("Alice", "Sales", 25, 70000),
    ("Bob", "Sales", 30, 75000),
    ("Charlie", "Engineering", 35, 90000),
    ("Diana", "Engineering", 28, 85000),
    ("Eve", "Marketing", 32, 65000)
]
columns = ["Name", "Department", "Age", "Salary"]
df = spark.createDataFrame(data, columns)

# 1. 保存和读取 CSV
df.coalesce(1).write.mode("overwrite").option("header", "true").csv("sample_data/csv_output")
csv_df = spark.read.option("header", "true").option("inferSchema", "true").csv("sample_data/csv_output")
print("从 CSV 读取的数据:")
csv_df.show()

# 2. 保存和读取 Parquet
df.write.mode("overwrite").parquet("sample_data/parquet_output")
parquet_df = spark.read.parquet("sample_data/parquet_output")
print("从 Parquet 读取的数据:")
parquet_df.show()

# 3. 保存和读取 JSON
df.write.mode("overwrite").json("sample_data/json_output")
json_df = spark.read.json("sample_data/json_output")
print("从 JSON 读取的数据:")
json_df.show()

# 4. JDBC 连接示例（仅展示语法，需要实际数据库）
"""
# 示例 JDBC 连接
jdbc_df = spark.read.format("jdbc") \
    .option("url", "jdbc:postgresql://localhost:5432/mydb") \
    .option("dbtable", "mytable") \
    .option("user", "username") \
    .option("password", "password") \
    .load()

# 写入数据库
df.write \
    .format("jdbc") \
    .option("url", "jdbc:postgresql://localhost:5432/mydb") \
    .option("dbtable", "target_table") \
    .option("user", "username") \
    .option("password", "password") \
    .mode("overwrite") \
    .save()
"""

# 5. 处理嵌套 JSON
nested_data = [
    ("Alice", {"address": {"city": "New York", "zip": "10001"}, "skills": ["Python", "Spark"]}),
    ("Bob", {"address": {"city": "San Francisco", "zip": "94105"}, "skills": ["Java", "Scala"]}),
    ("Charlie", {"address": {"city": "Chicago", "zip": "60601"}, "skills": ["Python", "SQL"]})
]
nested_schema = StructType([
    StructField("Name", StringType(), True),
    StructField("Info", StructType([
        StructField("address", StructType([
            StructField("city", StringType(), True),
            StructField("zip", StringType(), True)
        ]), True),
        StructField("skills", ArrayType(StringType()), True)
    ]), True)
])
nested_df = spark.createDataFrame(nested_data, nested_schema)

print("嵌套数据:")
nested_df.show(truncate=False)

# 访问嵌套字段
nested_df.select(
    "Name",
    col("Info.address.city").alias("City"),
    col("Info.address.zip").alias("ZipCode"),
    col("Info.skills").alias("Skills")
).show(truncate=False)

# 6. 处理复杂嵌套结构
complex_df = nested_df.withColumn("PrimarySkill", col("Info.skills")[0])
complex_df.select("Name", "City", "PrimarySkill").show()

spark.stop()
```

### 2. 性能优化技术

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.storagelevel import StorageLevel

spark = SparkSession.builder \
    .appName("Performance Optimization") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .getOrCreate()

# 创建大量示例数据用于性能演示
large_data = [(f"User{i}", f"Dept{i%10}", i%100, 50000 + (i%50)*1000) for i in range(10000)]
large_columns = ["Name", "Department", "Age", "Salary"]
large_df = spark.createDataFrame(large_data, large_columns)

print(f"原始分区数: {large_df.rdd.getNumPartitions()}")

# 1. 缓存/持久化
large_df.cache()  # 默认缓存到内存
# 或者指定缓存级别
# large_df.persist(StorageLevel.MEMORY_AND_DISK)

# 2. 分区优化
# 重新分区
repartitioned_df = large_df.repartition(col("Department"))
print(f"重新分区后分区数: {repartitioned_df.rdd.getNumPartitions()}")

# 合并分区（当分区过多时）
coalesced_df = large_df.coalesce(4)  # 减少到4个分区
print(f"合并后分区数: {coalesced_df.rdd.getNumPartitions()}")

# 3. 广播变量（用于小表连接大表）
small_data = [("Dept0", "Sales"), ("Dept1", "Engineering"), ("Dept2", "Marketing")]
small_df = spark.createDataFrame(small_data, ["DeptId", "DeptName"])

# 广播小表
from pyspark.sql.functions import broadcast
large_df_with_dept = large_df.withColumn("DeptId", expr("substring(Department, 4, 1)"))
result = large_df_with_dept.join(broadcast(small_df), large_df_with_dept.DeptId == small_df.DeptId)

# 4. 使用谓词下推（在读取时过滤）
# 示例：读取大型 CSV 文件时过滤
# filtered_df = spark.read.option("header", "true").csv("large_file.csv").filter(col("Age") > 30)

# 5. 列式存储优化（使用 Parquet）
# 保存为 Parquet（列式存储）
large_df.write.mode("overwrite").parquet("sample_data/large_parquet")
parquet_optimized = spark.read.parquet("sample_data/large_parquet")

# 6. 分桶表优化
# 分桶可以提高连接和聚合操作的性能
bucketed_df = large_df.write \
    .mode("overwrite") \
    .bucketBy(10, "Department") \
    .sortBy("Salary") \
    .saveAsTable("bucketed_table")

# 7. 优化连接顺序
# 将小表放在前面可以提高性能
optimized_join = small_df.join(large_df, large_df.Department == small_df.DeptId)

# 8. 使用适当的分区策略
# 基于数据分布选择分区策略
# Hash 分区
hash_partitioned = large_df.repartition(10, hash(col("Department")))

# Range 分区
range_partitioned = large_df.sortWithinPartitions("Salary")

print("性能优化示例完成")

# 执行操作来触发缓存
large_df.count()
print("数据已缓存")

spark.stop()
```

### 3. UDF (User Defined Functions)

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, col
from pyspark.sql.types import StringType, IntegerType, BooleanType
import re

spark = SparkSession.builder.appName("UDF Examples").getOrCreate()

# 创建示例数据
data = [
    ("Alice Johnson", 25, "alice.johnson@email.com", "Engineer"),
    ("Bob Smith", 30, "bob.smith@email.com", "Manager"),
    ("Charlie Brown", 35, "charlie.brown@email.com", "Analyst"),
    ("Diana Wilson", 28, "diana.wilson@email.com", "Engineer"),
    ("Eve Davis", 32, "eve.davis@email.com", "Manager")
]
columns = ["Name", "Age", "Email", "Job"]
df = spark.createDataFrame(data, columns)

# 1. 定义和使用 Python UDF
def extract_first_name(full_name):
    """提取全名中的名字"""
    if full_name:
        return full_name.split(" ")[0]
    return None

def is_adult(age):
    """判断是否成年"""
    return age >= 30

def validate_email(email):
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

# 注册 UDF
extract_first_name_udf = udf(extract_first_name, StringType())
is_adult_udf = udf(is_adult, BooleanType())
validate_email_udf = udf(validate_email, BooleanType())

# 应用 UDF
df_with_udf = df.withColumn("FirstName", extract_first_name_udf(col("Name"))) \
               .withColumn("IsAdult", is_adult_udf(col("Age"))) \
               .withColumn("EmailValid", validate_email_udf(col("Email")))

print("应用 UDF 后的数据:")
df_with_udf.show()

# 2. 高阶函数 UDF（处理数组和复杂类型）
from pyspark.sql.types import ArrayType

def process_skills(skills):
    """处理技能数组，返回高级技能"""
    if skills:
        return [skill for skill in skills if "Advanced" in skill or "Senior" in skill]
    return []

# 假设有技能数据
skills_data = [
    ("Alice", ["Python", "Spark", "Advanced Analytics"]),
    ("Bob", ["Java", "Database", "Senior Developer"]),
    ("Charlie", ["SQL", "Python", "Machine Learning"])
]
skills_df = spark.createDataFrame(skills_data, ["Name", "Skills"])

# 应用数组处理 UDF
process_skills_udf = udf(process_skills, ArrayType(StringType()))
skills_processed = skills_df.withColumn("AdvancedSkills", process_skills_udf(col("Skills")))
print("技能处理结果:")
skills_processed.show(truncate=False)

# 3. SQL UDF（在 SQL 中使用）
spark.udf.register("extract_first_name_sql", extract_first_name, StringType())
spark.udf.register("calculate_bonus", lambda salary: salary * 0.1, DoubleType())

# 在 SQL 中使用 UDF
df.createOrReplaceTempView("employees")
sql_result = spark.sql("""
    SELECT 
        Name,
        Age,
        Email,
        extract_first_name_sql(Name) as FirstName,
        Salary,
        calculate_bonus(Salary) as Bonus
    FROM employees
    WHERE calculate_bonus(Salary) > 5000
""")

print("SQL 中使用 UDF 的结果:")
sql_result.show()

# 4. 优化 UDF 性能 - 向量化 UDF (Pandas UDF)
from pyspark.sql.functions import pandas_udf
from pyspark.sql.types import DoubleType
import pandas as pd

@pandas_udf(returnType=DoubleType())
def vectorized_bonus(salaries: pd.Series) -> pd.Series:
    """向量化计算奖金"""
    return salaries * 0.15

df_with_vectorized_bonus = df.withColumn("VectorizedBonus", vectorized_bonus(col("Salary")))
print("向量化 UDF 结果:")
df_with_vectorized_bonus.show()

# 5. 复杂 UDF 示例 - 清洗和标准化数据
def clean_job_title(job_title):
    """清洗和标准化职位标题"""
    if job_title:
        # 转换为小写并标准化
        job_title = job_title.lower()
        job_title = job_title.strip()
        # 替换常见的职位变体
        replacements = {
            'eng': 'engineer',
            'mgr': 'manager', 
            'analyst': 'analyst',
            'dev': 'developer'
        }
        
        for old, new in replacements.items():
            if old in job_title:
                job_title = job_title.replace(old, new)
        
        return job_title.title()
    return None

clean_job_title_udf = udf(clean_job_title, StringType())
df_cleaned = df.withColumn("CleanedJob", clean_job_title_udf(col("Job")))
print("职位标题清洗结果:")
df_cleaned.show()

spark.stop()
```

## 专家篇 - 大神

### 1. 大数据处理最佳实践

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
import time

# 高性能配置
spark = SparkSession.builder \
    .appName("Big Data Processing Best Practices") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .config("spark.sql.adaptive.skewJoin.enabled", "true") \
    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
    .config("spark.sql.execution.arrow.pyspark.enabled", "true") \
    .getOrCreate()

# 创建大型数据集用于演示
print("创建大型数据集...")
large_data = [(f"User{i}", f"Dept{i%50}", i%1000, 30000 + (i%100)*500) for i in range(1000000)]
large_columns = ["Name", "Department", "Age", "Salary"]
large_df = spark.createDataFrame(large_data, large_columns)

print(f"数据集大小: {large_df.count()} 行")
print(f"分区数: {large_df.rdd.getNumPartitions()}")

# 1. 数据倾斜处理
print("\n1. 数据倾斜处理示例")

# 创建倾斜数据
skewed_data = []
for i in range(1000000):
    dept = "CommonDept" if i < 800000 else f"Dept{i%199}"  # 80%数据集中在CommonDept
    skewed_data.append((f"User{i}", dept, i%100, 30000 + (i%50)*1000))
    
skewed_df = spark.createDataFrame(skewed_data, large_columns)

# 方案1: 使用随机前缀处理倾斜
def handle_skew(df, skew_column, prefix_column="skew_prefix"):
    # 为倾斜键添加随机前缀
    df_with_prefix = df.withColumn(prefix_column, 
                                  when(col(skew_column) == "CommonDept", 
                                       (rand() * 100).cast(IntegerType()))
                                  .otherwise(lit(0)))
    
    # 分组时考虑前缀
    result = df_with_prefix.groupBy(skew_column, prefix_column).agg(
        avg("Salary").alias("AvgSalary"),
        count("*").alias("Count")
    ).groupBy(skew_column).agg(
        avg("AvgSalary").alias("FinalAvgSalary"),
        sum("Count").alias("FinalCount")
    )
    
    return result

skew_result = handle_skew(skewed_df, "Department")
print("数据倾斜处理结果:")
skew_result.show(20)

# 2. 动态分区裁剪
print("\n2. 动态分区裁剪示例")
# 创建分区表
partitioned_df = large_df.withColumn("Year", lit(2023)).withColumn("Month", month(current_date()))
partitioned_df.write \
    .mode("overwrite") \
    .partitionBy("Year", "Month") \
    .parquet("sample_data/partitioned_data")

# 读取时利用分区裁剪
filtered_partitioned = spark.read.parquet("sample_data/partitioned_data").filter(col("Year") == 2023)
print(f"分区裁剪后数据量: {filtered_partitioned.count()}")

# 3. 广播哈希连接优化
print("\n3. 广播哈希连接优化")
small_lookup = [(f"Dept{i}", f"Location{i}") for i in range(50)]
small_df = spark.createDataFrame(small_lookup, ["Department", "Location"])

# 使用广播变量优化连接
from pyspark.sql.functions import broadcast
optimized_join = large_df.join(broadcast(small_df), "Department")
print("广播连接结果预览:")
optimized_join.limit(5).select("Name", "Department", "Location").show()

# 4. 自适应查询执行 (AQE)
print("\n4. 自适应查询执行功能")
# AQE 会在运行时优化查询计划
adaptive_result = large_df.groupBy("Department").agg(
    avg("Salary").alias("AvgSalary"),
    max("Age").alias("MaxAge"),
    count("*").alias("Count")
).orderBy(desc("Count"))

print("自适应查询执行结果:")
adaptive_result.show(10)

# 5. 内存优化和存储级别
print("\n5. 内存优化策略")
from pyspark.storagelevel import StorageLevel

# 根据使用模式选择合适的存储级别
frequently_used_df = large_df.filter(col("Salary") > 50000)
frequently_used_df.persist(StorageLevel.MEMORY_AND_DISK_SER)  # 序列化存储节省内存

rarely_used_df = large_df.filter(col("Age") < 25)
rarely_used_df.persist(StorageLevel.DISK_ONLY)  # 仅磁盘存储

# 6. 数据压缩
print("\n6. 数据压缩优化")
# 使用列式存储和压缩
large_df.write \
    .mode("overwrite") \
    .option("compression", "snappy") \
    .parquet("sample_data/compressed_data")

compressed_df = spark.read.parquet("sample_data/compressed_data")
print(f"压缩数据读取: {compressed_df.count()} 行")

# 7. 自定义分区器
print("\n7. 自定义分区策略")
# 根据业务需求自定义分区
def custom_partition_key(dept, total_partitions):
    # 自定义分区逻辑，例如根据部门重要性分配不同分区数
    dept_hash = hash(dept)
    return dept_hash % total_partitions

# 使用 repartition 按特定列重新分区
optimally_partitioned = large_df.repartition(20, col("Department"))
print(f"优化后分区数: {optimally_partitioned.rdd.getNumPartitions()}")

# 8. 缓存策略
print("\n8. 智能缓存策略")
# 识别热点数据并缓存
high_earners = large_df.filter(col("Salary") > 80000)
high_earners.cache()
high_earners.count()  # 触发缓存

# 多次使用已缓存的数据
avg_high_earner_age = high_earners.agg(avg("Age")).collect()[0][0]
max_high_earner_salary = high_earners.agg(max("Salary")).collect()[0][0]

print(f"高收入员工平均年龄: {avg_high_earner_age}")
print(f"高收入员工最高薪资: {max_high_earner_salary}")

# 及时释放不需要的缓存
high_earners.unpersist()

print("\n大数据处理最佳实践演示完成")

spark.stop()
```

### 2. 流处理 (Structured Streaming)

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
import time

# 创建支持流处理的 SparkSession
spark = SparkSession.builder \
    .appName("Structured Streaming") \
    .config("spark.sql.streaming.checkpointLocation", "streaming_checkpoint") \
    .getOrCreate()

# 1. 简单的流处理示例
# 注意：实际运行需要有数据源，这里展示语法结构

"""
# 模拟流数据源（实际使用时可能是 Kafka、Socket 等）
# 从 Socket 读取流数据的示例
lines = spark \
    .readStream \
    .format("socket") \
    .option("host", "localhost") \
    .option("port", 9999) \
    .load()

# 处理流数据
words = lines.select(explode(split(lines.value, " ")).alias("word"))
wordCounts = words.groupBy("word").count()

# 输出结果
query = wordCounts.writeStream \
    .outputMode("complete") \
    .format("console") \
    .trigger(processingTime='10 seconds') \
    .start()

query.awaitTermination()
"""

# 2. 文件流处理示例
def create_file_streaming_example():
    print("文件流处理示例")
    
    # 假设我们有不断写入的 JSON 文件目录
    # 实际场景中这些文件会由其他进程不断写入
    streaming_df = spark \
        .readStream \
        .schema(StructType([
            StructField("Name", StringType(), True),
            StructField("Department", StringType(), True), 
            StructField("Salary", IntegerType(), True),
            StructField("Timestamp", TimestampType(), True)
        ])) \
        .json("streaming_input/")
    
    # 窗口聚合操作
    windowed_counts = streaming_df \
        .withWatermark("Timestamp", "10 minutes") \
        .groupBy(
            window(col("Timestamp"), "1 minute", "30 seconds"),
            col("Department")
        ) \
        .agg(sum("Salary").alias("TotalSalary"), count("*").alias("RecordCount"))
    
    # 写入结果到控制台
    query = windowed_counts.writeStream \
        .outputMode("update") \
        .format("console") \
        .option("truncate", False) \
        .trigger(processingTime='5 seconds') \
        .start()
    
    return query

# 3. Kafka 流处理示例（语法展示）
def kafka_streaming_syntax():
    """
    # 从 Kafka 读取数据
    kafka_df = spark \
        .readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", "localhost:9092") \
        .option("subscribe", "input-topic") \
        .load()
    
    # 解析 JSON 数据
    parsed_df = kafka_df.select(
        from_json(col("value").cast("string"), schema).alias("data")
    ).select("data.*")
    
    # 处理数据
    processed_df = parsed_df.select(
        col("Name"),
        col("Department"), 
        col("Salary"),
        current_timestamp().alias("ProcessingTime")
    )
    
    # 写入结果到 Kafka
    query = processed_df.writeStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", "localhost:9092") \
        .option("topic", "output-topic") \
        .option("checkpointLocation", "kafka_checkpoint") \
        .start()
    """
    print("Kafka 流处理语法示例（需要实际 Kafka 集群）")

# 4. 流处理中的水印（Watermarking）
def watermarking_example():
    print("水印处理示例")
    
    # 水印用于处理延迟数据
    schema = StructType([
        StructField("event_time", TimestampType(), True),
        StructField("user_id", StringType(), True),
        StructField("action", StringType(), True)
    ])
    
    """
    # 流数据源（实际使用）
    stream_df = spark.readStream \
        .schema(schema) \
        .json("streaming_events/")
    
    # 应用水印，允许延迟数据最多 10 分钟
    windowed_df = stream_df \
        .withWatermark("event_time", "10 minutes") \
        .groupBy(
            window(col("event_time"), "5 minutes", "1 minute"),
            col("user_id")
        ) \
        .agg(count("action").alias("action_count"))
    
    query = windowed_df.writeStream \
        .outputMode("update") \
        .format("console") \
        .start()
    """
    print("水印处理逻辑：处理延迟数据并设置最大延迟容忍度")

# 5. 流处理中的连接操作
def stream_join_example():
    print("流处理连接操作示例")
    
    # 假设有实时流和静态维度表
    """
    # 实时流
    streaming_df = spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", "localhost:9092") \
        .option("subscribe", "transactions") \
        .load()
    
    # 静态维度表
    static_df = spark.read.parquet("reference_data/")
    
    # 流-静态连接
    joined_df = streaming_df.join(
        static_df, 
        streaming_df.product_id == static_df.id, 
        "inner"
    )
    
    query = joined_df.writeStream \
        .outputMode("append") \
        .format("parquet") \
        .option("path", "output_path/") \
        .option("checkpointLocation", "join_checkpoint/") \
        .start()
    """
    print("流处理连接：流数据与静态数据的连接操作")

# 执行示例函数
print("流处理功能演示:")
create_file_streaming_example()  # 仅展示语法
kafka_streaming_syntax()
watermarking_example()
stream_join_example()

print("\n流处理概念演示完成")
spark.stop()
```

### 3. 机器学习与 MLLib

```python
from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler, StringIndexer, OneHotEncoder, StandardScaler
from pyspark.ml.classification import LogisticRegression, RandomForestClassifier
from pyspark.ml.regression import LinearRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator, MulticlassClassificationEvaluator, RegressionEvaluator
from pyspark.ml.tuning import CrossValidator, ParamGridBuilder
import numpy as np

spark = SparkSession.builder.appName("PySpark ML Examples").getOrCreate()

# 1. 数据预处理
print("1. 数据预处理示例")

# 创建示例机器学习数据集
data = []
for i in range(10000):
    age = np.random.randint(20, 65)
    income = np.random.randint(30000, 150000)
    education = np.random.choice(['High School', 'Bachelor', 'Master', 'PhD'])
    experience = np.random.randint(0, 40)
    # 创建一个简单的标签（例如：是否有贷款违约风险）
    risk = 1 if (age < 30 and income < 50000) or (experience < 5 and income < 40000) else 0
    data.append((age, income, education, experience, float(risk)))

ml_df = spark.createDataFrame(data, ["Age", "Income", "Education", "Experience", "Risk"])

print("原始数据预览:")
ml_df.show(5)

# 2. 特征工程
print("\n2. 特征工程")

# 字符串索引化
string_indexer = StringIndexer(inputCol="Education", outputCol="EducationIndex")
indexed_df = string_indexer.fit(ml_df).transform(ml_df)

# 独热编码
encoder = OneHotEncoder(inputCol="EducationIndex", outputCol="EducationVec")
encoded_df = encoder.transform(indexed_df)

# 特征向量化
assembler = VectorAssembler(
    inputCols=["Age", "Income", "Experience", "EducationVec"],
    outputCol="Features"
)
assembled_df = assembler.transform(encoded_df)

# 特征标准化
scaler = StandardScaler(inputCol="Features", outputCol="ScaledFeatures")
scaled_df = scaler.fit(assembled_df).transform(assembled_df)

print("特征工程后数据预览:")
scaled_df.select("Age", "Income", "Experience", "Education", "ScaledFeatures", "Risk").show(3, truncate=False)

# 3. 训练分类模型
print("\n3. 训练分类模型")

# 分割数据集
train_df, test_df = scaled_df.randomSplit([0.8, 0.2], seed=42)

# 逻辑回归模型
lr = LogisticRegression(
    featuresCol="ScaledFeatures",
    labelCol="Risk",
    maxIter=100
)

# 训练模型
lr_model = lr.fit(train_df)

# 预测
lr_predictions = lr_model.transform(test_df)

print("逻辑回归预测结果预览:")
lr_predictions.select("Risk", "prediction", "probability").show(10)

# 4. 模型评估
print("\n4. 模型评估")

# 二分类评估器
evaluator = BinaryClassificationEvaluator(
    labelCol="Risk",
    rawPredictionCol="rawPrediction",
    metricName="areaUnderROC"
)

lr_auc = evaluator.evaluate(lr_predictions)
print(f"逻辑回归 AUC: {lr_auc:.4f}")

# 多分类评估器（准确率）
multi_evaluator = MulticlassClassificationEvaluator(
    labelCol="Risk",
    predictionCol="prediction",
    metricName="accuracy"
)

lr_accuracy = multi_evaluator.evaluate(lr_predictions)
print(f"逻辑回归准确率: {lr_accuracy:.4f}")

# 5. 随机森林模型
print("\n5. 随机森林模型")

rf = RandomForestClassifier(
    featuresCol="ScaledFeatures",
    labelCol="Risk",
    numTrees=100,
    maxDepth=10
)

rf_model = rf.fit(train_df)
rf_predictions = rf_model.transform(test_df)

rf_auc = evaluator.evaluate(rf_predictions)
rf_accuracy = multi_evaluator.evaluate(rf_predictions)

print(f"随机森林 AUC: {rf_auc:.4f}")
print(f"随机森林准确率: {rf_accuracy:.4f}")

# 6. 管道化处理
print("\n6. 机器学习管道")

# 创建完整的 ML 管道
pipeline = Pipeline(stages=[
    StringIndexer(inputCol="Education", outputCol="EducationIndex"),
    OneHotEncoder(inputCol="EducationIndex", outputCol="EducationVec"),
    VectorAssembler(
        inputCols=["Age", "Income", "Experience", "EducationVec"],
        outputCol="Features"
    ),
    StandardScaler(inputCol="Features", outputCol="ScaledFeatures"),
    LogisticRegression(featuresCol="ScaledFeatures", labelCol="Risk")
])

# 训练管道
pipeline_model = pipeline.fit(ml_df)

# 预测
pipeline_predictions = pipeline_model.transform(ml_df)
print("管道预测结果预览:")
pipeline_predictions.select("Risk", "prediction").show(10)

# 7. 超参数调优
print("\n7. 超参数调优")

# 为逻辑回归创建参数网格
lr_tuning = LogisticRegression(featuresCol="ScaledFeatures", labelCol="Risk")

param_grid = ParamGridBuilder() \
    .addGrid(lr_tuning.regParam, [0.01, 0.1, 1.0]) \
    .addGrid(lr_tuning.elasticNetParam, [0.0, 0.5, 1.0]) \
    .build()

crossval = CrossValidator(
    estimator=lr_tuning,
    estimatorParamMaps=param_grid,
    evaluator=evaluator,
    numFolds=5
)

# 执行交叉验证
cv_model = crossval.fit(train_df)
cv_predictions = cv_model.transform(test_df)
cv_auc = evaluator.evaluate(cv_predictions)

print(f"交叉验证最佳模型 AUC: {cv_auc:.4f}")
print(f"最佳参数: {cv_model.bestModel.extractParamMap()}")

# 8. 回归模型
print("\n8. 回归模型示例")

# 准备回归数据
regression_data = []
for i in range(10000):
    age = np.random.randint(22, 65)
    experience = np.random.randint(0, 40)
    education_years = np.random.randint(12, 20)  # 教育年限
    # 创建薪资数据，与特征有一定的线性关系
    salary = 30000 + age * 1000 + experience * 1500 + education_years * 2000 + np.random.normal(0, 10000)
    regression_data.append((age, experience, education_years, float(salary)))

reg_df = spark.createDataFrame(regression_data, ["Age", "Experience", "EducationYears", "Salary"])

# 特征工程
reg_assembler = VectorAssembler(
    inputCols=["Age", "Experience", "EducationYears"],
    outputCol="Features"
)
reg_assembled = reg_assembler.transform(reg_df)

# 分割数据
reg_train, reg_test = reg_assembled.randomSplit([0.8, 0.2], seed=42)

# 线性回归
lr_reg = LinearRegression(
    featuresCol="Features",
    labelCol="Salary"
)

lr_reg_model = lr_reg.fit(reg_train)
reg_predictions = lr_reg_model.transform(reg_test)

# 回归评估
reg_evaluator = RegressionEvaluator(
    labelCol="Salary",
    predictionCol="prediction",
    metricName="rmse"
)

rmse = reg_evaluator.evaluate(reg_predictions)
print(f"线性回归 RMSE: {rmse:.2f}")

reg_evaluator_r2 = RegressionEvaluator(
    labelCol="Salary",
    predictionCol="prediction",
    metricName="r2"
)
r2 = reg_evaluator_r2.evaluate(reg_predictions)
print(f"线性回归 R²: {r2:.4f}")

print("\n机器学习功能演示完成")

spark.stop()
```

### 4. 高级优化和监控

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark import SparkContext
import time

# 创建带有详细配置的 SparkSession
spark = SparkSession.builder \
    .appName("Advanced Optimization and Monitoring") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .config("spark.sql.adaptive.skewJoin.enabled", "true") \
    .config("spark.sql.adaptive.localShuffleReader.enabled", "true") \
    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
    .config("spark.sql.execution.arrow.pyspark.enabled", "true") \
    .config("spark.sql.broadcastTimeout", "36000") \
    .getOrCreate()

sc = spark.sparkContext

# 1. 动态资源分配
print("1. 动态资源分配配置")
# 这些配置通常在集群环境中使用
"""
sc._jsc.sc().addSparkListener(
    # 可以添加自定义监听器来监控和调整资源
)
"""

# 2. 性能监控和调试
def performance_monitoring_example():
    print("\n2. 性能监控示例")
    
    # 创建测试数据
    data = [(i, f"value_{i}", i*2) for i in range(100000)]
    df = spark.createDataFrame(data, ["id", "value", "computed"])
    
    # 监控操作的执行时间
    start_time = time.time()
    
    # 复杂操作
    result = df.filter(col("id") > 50000) \
              .withColumn("new_value", col("computed") * 3) \
              .groupBy((col("id") / 1000).cast("int").alias("group")) \
              .agg(
                  avg("computed").alias("avg_computed"),
                  count("*").alias("count")
              ) \
              .orderBy(desc("avg_computed"))
    
    # 触发执行
    count = result.count()
    end_time = time.time()
    
    print(f"操作完成，结果行数: {count}")
    print(f"执行时间: {end_time - start_time:.2f} 秒")
    
    # 查看执行计划
    print("\n执行计划:")
    result.explain()

performance_monitoring_example()

# 3. 内存管理
print("\n3. 内存管理")

# 查看当前内存使用情况
print(f"活跃的执行器数量: {sc.statusTracker().getActiveExecutorCount()}")
print(f"分区数量: {spark.range(10000).rdd.getNumPartitions()}")

# 4. 缓存策略优化
def caching_strategies():
    print("\n4. 缓存策略优化")
    
    # 创建数据
    df = spark.range(1000000).withColumn("value", col("id") * 2)
    
    # 不同的缓存策略对比
    from pyspark.storagelevel import StorageLevel
    
    # 策略1: 内存优先
    df1 = df.filter(col("id") > 500000)
    df1.persist(StorageLevel.MEMORY_ONLY)
    print(f"内存优先缓存 - 计数: {df1.count()}")
    df1.unpersist()
    
    # 策略2: 内存磁盘序列化
    df2 = df.filter((col("id") > 250000) & (col("id") < 750000))
    df2.persist(StorageLevel.MEMORY_AND_DISK_SER)
    print(f"内存磁盘序列化缓存 - 计数: {df2.count()}")
    df2.unpersist()
    
    # 策略3: 磁盘优先（用于大数据集）
    df3 = df.filter(col("id") < 100000)
    df3.persist(StorageLevel.DISK_ONLY)
    print(f"磁盘优先缓存 - 计数: {df3.count()}")
    df3.unpersist()

caching_strategies()

# 5. 自定义序列化器
print("\n5. 自定义序列化器优化")
# 已在 SparkSession 配置中设置 Kryo 序列化器

# 6. 广播变量优化
def broadcast_optimization():
    print("\n6. 广播变量优化")
    
    # 创建大表和小表
    large_df = spark.range(1000000).withColumn("category", (col("id") % 100).cast("string"))
    small_df = spark.range(100).withColumn("category", col("id").cast("string")).withColumn("category_name", concat(lit("Category_"), col("category")))
    
    # 使用广播连接
    from pyspark.sql.functions import broadcast
    
    start_time = time.time()
    broadcast_result = large_df.join(broadcast(small_df), "category")
    count = broadcast_result.count()
    broadcast_time = time.time() - start_time
    
    print(f"广播连接结果: {count} 行，用时: {broadcast_time:.2f} 秒")

broadcast_optimization()

# 7. 分区优化
def partition_optimization():
    print("\n7. 分区优化")
    
    # 创建分区数据
    df = spark.range(1000000).withColumn("partition_key", (col("id") % 10).cast("int"))
    
    print(f"原始分区数: {df.rdd.getNumPartitions()}")
    
    # 重新分区以优化后续操作
    repartitioned_df = df.repartition(20, "partition_key")
    print(f"重新分区后: {repartitioned_df.rdd.getNumPartitions()}")
    
    # 合并分区（当分区过多时）
    coalesced_df = df.coalesce(5)
    print(f"合并分区后: {coalesced_df.rdd.getNumPartitions()}")
    
    # 按键排序分区
    sorted_df = df.sortWithinPartitions("id")
    print(f"排序分区完成，分区数: {sorted_df.rdd.getNumPartitions()}")

partition_optimization()

# 8. 自定义累加器
print("\n8. 自定义累加器")

# 创建累加器来收集统计信息
long_acc = sc.accumulator(0, name="long_values_count")
string_acc = sc.accumulator(0, name="string_values_count")

# 使用累加器
sample_df = spark.range(10000).withColumn("type", when(col("id") % 2 == 0, "even").otherwise("odd"))

def process_with_accumulator(iterator):
    long_count = 0
    string_count = 0
    for row in iterator:
        if row["id"] % 2 == 0:
            long_count += 1
        string_count += 1
    long_acc.add(long_count)
    string_acc.add(string_count)
    yield [row]

# 应用函数到 RDD
sample_rdd = sample_df.rdd.mapPartitions(process_with_accumulator)
sample_rdd.collect()  # 触发执行

print(f"累加器统计 - 长整型计数: {long_acc.value}, 字符串计数: {string_acc.value}")

# 9. 性能调优参数
print("\n9. 性能调优参数设置")
print("已配置的优化参数:")
print("- 自适应查询执行: 启用")
print("- 动态分区合并: 启用")
print("- 倾斜连接处理: 启用")
print("- 向量化执行: 启用")
print("- Kryo 序列化器: 启用")

# 10. 错误处理和恢复
print("\n10. 错误处理和恢复策略")

def safe_data_processing():
    """安全的数据处理模式"""
    try:
        # 模拟数据处理
        df = spark.range(10000).withColumn("value", col("id") * 2)
        
        # 安全的转换操作
        processed_df = df.filter(col("id") > 0) \
                        .withColumn("safe_div", 
                                   when(col("value") != 0, col("id") / col("value"))
                                   .otherwise(None))
        
        # 检查结果
        count = processed_df.count()
        null_count = processed_df.filter(col("safe_div").isNull()).count()
        
        print(f"处理完成: {count} 行，其中 {null_count} 行为 null")
        
        return processed_df
        
    except Exception as e:
        print(f"数据处理错误: {str(e)}")
        # 在实际应用中，这里会有更详细的错误处理逻辑
        return None

safe_result = safe_data_processing()

print("\n高级优化和监控演示完成")

spark.stop()
```

## 总结

这个 PySpark 学习指南涵盖了从基础到高级的所有重要概念：

1. **入门级**: DataFrame 基础操作、数据创建、基本转换
2. **中级**: 高级 DataFrame 操作、连接、窗口函数
3. **高级**: 数据源操作、性能优化、UDF
4. **专家级**: 大数据处理最佳实践、流处理、机器学习、高级优化

每一步都有实际的代码示例和解释，帮助你逐步掌握 PySpark 的强大功能。