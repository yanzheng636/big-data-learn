# Spark 学习笔记 - PySpark 版

## 1. PySpark 简介

PySpark 是 Apache Spark 的 Python API，它为 Python 开发者提供了一个强大的大数据处理平台。通过 PySpark，Python 开发者可以利用 Spark 的分布式计算能力来处理大规模数据集，包括结构化数据（DataFrame）、机器学习、流处理和图计算等。

### 主要特性
- **Python 集成**：使用 Python 语法和库，方便 Python 开发者学习和使用。
- **高性能**：利用 Spark 的内存计算和优化执行引擎，实现快速数据处理。
- **丰富的功能**：支持 SQL 查询、机器学习、流处理和图计算等多种数据处理任务。
- **与 Python 生态整合**：可以与 pandas、NumPy 等 Python 数据科学库协同工作。

### 1.1 Spark为什么比 MapReduce 高效 
 1. Spark 在计算中内存优先,效率高而 MapReduce 是中间结果写进磁盘操作,效率低
 2. Lazy 计算: MapReduce 独立运行,Spark 基于有向无环图遇到行动算子才会进行计算
3. 计算模型: Spark: 合并多个 Map和 Reduce,减少 Shuffle 操作,MapReduce 是固定流程


## 2. 安装与配置

```bash
pip install pyspark
```

### 验证安装
```python
from pyspark.sql import SparkSession

# 创建 SparkSession
spark = SparkSession.builder \
    .appName("PySpark Example") \
    .getOrCreate()

print(spark.version)
```

## 3. SparkSession 详解

SparkSession 是 PySpark 2.0 之后的入口点，用于创建 DataFrame、注册表、执行 SQL、配置参数等。

### 创建 SparkSession
```python
from pyspark.sql import SparkSession

# 基本配置
spark = SparkSession.builder \
    .appName("My PySpark Application") \
    .getOrCreate()

# 高级配置示例
spark = SparkSession.builder \
    .appName("Advanced PySpark Application") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .config("spark.executor.memory", "4g") \
    .config("spark.driver.memory", "2g") \
    .getOrCreate()
```

### SparkSession 重要方法
- `spark.read` - 用于读取数据
- `spark.sql` - 执行 SQL 查询
- `spark.range` - 创建数字序列 DataFrame
- `spark.stop()` - 停止 SparkSession

## 4. DataFrame 创建与操作

PySpark DataFrame 是分布式的数据集合，具有命名列，类似于关系型数据库中的表或 pandas DataFrame。

### 创建 DataFrame 的方法

#### 从列表创建
```python
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, IntegerType

spark = SparkSession.builder.appName("DataFrame Creation").getOrCreate()

# 从 Python 列表创建 DataFrame
data = [("Alice", 25, "Engineer"), 
        ("Bob", 30, "Manager"), 
        ("Charlie", 35, "Analyst")]

columns = ["Name", "Age", "Position"]
df = spark.createDataFrame(data, columns)
df.show()
```

#### 从 pandas DataFrame 转换
```python
import pandas as pd

# 创建 pandas DataFrame
pandas_df = pd.DataFrame({
    'name': ['Alice', 'Bob', 'Charlie'],
    'age': [25, 30, 35],
    'salary': [50000, 60000, 70000]
})

# 转换为 PySpark DataFrame
spark_df = spark.createDataFrame(pandas_df)
spark_df.show()
```

#### 从外部数据源读取
```python
# 读取 CSV 文件
df = spark.read.csv("path/to/file.csv", header=True, inferSchema=True)

# 读取 JSON 文件
df = spark.read.json("path/to/file.json")

# 读取 Parquet 文件
df = spark.read.parquet("path/to/file.parquet")

# 读取数据库表
df = spark.read \
    .format("jdbc") \
    .option("url", "jdbc:postgresql://localhost:5432/mydb") \
    .option("dbtable", "mytable") \
    .option("user", "username") \
    .option("password", "password") \
    .load()
```

### DataFrame 基本操作

#### 查看数据
```python
# 显示数据
df.show(10)  # 显示前10行
df.show(10, truncate=False)  # 不截断长列

# 显示数据结构
df.printSchema()

# 获取基本统计信息
df.describe().show()

# 获取 DataFrame 信息
print(f"行数: {df.count()}")
print(f"列数: {len(df.columns)}")
print(f"列名: {df.columns}")
```

#### 列操作
```python
from pyspark.sql.functions import col, lit, when, concat, upper, lower

# 选择列
df.select("Name", "Age").show()
df.select(df.Name, df.Age).show()
df.select(col("Name"), col("Age")).show()

# 添加列
df_with_new_col = df.withColumn("Age_Group", 
                                 when(col("Age") < 30, "Young")
                                 .when(col("Age") < 40, "Middle")
                                 .otherwise("Senior"))

# 重命名列
df_renamed = df.withColumnRenamed("Name", "Full_Name")

# 删除列
df_dropped = df.drop("Position")

# 条件列操作
df_filtered = df.filter(col("Age") > 25)
df_filtered = df.where(col("Position") == "Engineer")
```

#### 数据转换操作
```python
# 排序
df_sorted = df.orderBy("Age")
df_sorted = df.orderBy(col("Age").desc())

# 分组聚合
df_grouped = df.groupBy("Position").agg({"Age": "avg", "Name": "count"})
df_grouped.show()

# 连接操作
df2 = spark.createDataFrame([("Alice", "IT"), ("Bob", "Finance")], ["Name", "Department"])
joined_df = df.join(df2, "Name", "inner")
joined_df.show()

# 去重
df_distinct = df.distinct()
df_unique = df.dropDuplicates(["Name"])

# 排序并取前N行
top_3 = df.orderBy(col("Age").desc()).limit(3)
```

## 5. PySpark SQL 操作

PySpark 支持使用 SQL 语法进行数据查询和操作。

### 注册临时视图
```python
# 注册为临时视图
df.createOrReplaceTempView("employees")

# 执行 SQL 查询
result = spark.sql("""
    SELECT Name, Age, Position 
    FROM employees 
    WHERE Age > 25 
    ORDER BY Age DESC
""")
result.show()
```

### 复杂 SQL 查询示例
```python
# 聚合查询
spark.sql("""
    SELECT Position, 
           COUNT(*) as Employee_Count,
           AVG(Age) as Avg_Age,
           MAX(Age) as Max_Age
    FROM employees
    GROUP BY Position
    HAVING COUNT(*) > 1
""").show()

# 窗口函数
spark.sql("""
    SELECT Name, Age, Position,
           ROW_NUMBER() OVER (PARTITION BY Position ORDER BY Age DESC) as rn
    FROM employees
""").show()
```

## 6. 数据处理与清洗

### 处理缺失值
```python
from pyspark.sql.functions import isnan, isnull, when, col

# 检查缺失值
df.select([count(when(isnan(c) | isnull(c), c)).alias(c) for c in df.columns]).show()

# 删除包含缺失值的行
df_cleaned = df.na.drop()

# 填充缺失值
df_filled = df.na.fill({"Age": 0, "Position": "Unknown"})

# 替换特定值
df_replaced = df.replace("Unknown", "N/A", "Position")
```

### 数据类型转换
```python
from pyspark.sql.types import DoubleType, IntegerType

# 类型转换
df_converted = df.withColumn("Age", col("Age").cast(IntegerType())) \
                 .withColumn("Salary", col("Salary").cast(DoubleType()))
```

## 7. 机器学习（MLlib）

PySpark 提供了 MLlib 库用于大规模机器学习。

### 数据预处理
```python
from pyspark.ml.feature import VectorAssembler, StringIndexer, StandardScaler
from pyspark.ml import Pipeline

# 特征向量化
assembler = VectorAssembler(
    inputCols=["Age", "Salary"], 
    outputCol="features"
)

# 字符串索引化
string_indexer = StringIndexer(inputCol="Position", outputCol="Position_Index")

# 创建处理管道
pipeline = Pipeline(stages=[string_indexer, assembler])
model = pipeline.fit(df)
transformed_df = model.transform(df)
```

### 训练机器学习模型
```python
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator

# 训练逻辑回归模型
lr = LogisticRegression(featuresCol="features", labelCol="label")
lr_model = lr.fit(transformed_df)

# 预测
predictions = lr_model.transform(transformed_df)
predictions.select("features", "label", "prediction").show()
```

## 8. 性能优化技巧

### 分区优化
```python
# 重新分区
df_repartitioned = df.repartition(10)  # 重设为10个分区

# 按列分区
df_partitioned = df.repartition(col("Position"))

# 合并分区（减少分区数量）
df_coalesced = df.coalesce(5)
```

### 缓存和持久化
```python
from pyspark import StorageLevel

# 缓存 DataFrame
df.cache()

# 或者使用不同的存储级别
df.persist(StorageLevel.MEMORY_AND_DISK_SER)

# 检查是否缓存
print(df.is_cached)

# 取消缓存
df.unpersist()
```

### 广播变量和累加器
```python
# 广播变量（用于大变量在集群间共享）
broadcast_var = spark.sparkContext.broadcast({"key1": "value1", "key2": "value2"})

# 使用广播变量
result = df.map(lambda row: process_row(row, broadcast_var.value))

# 累加器（用于聚合操作）
acc = spark.sparkContext.accumulator(0)

def update_counter(row):
    global acc
    acc += 1
    return row

df.rdd.map(update_counter).collect()
print(f"处理了 {acc.value} 行数据")
```

## 9. 实际应用示例

### 处理大型 CSV 数据
```python
def process_large_csv():
    # 读取大型 CSV
    df = spark.read.csv("large_file.csv", header=True, inferSchema=True)
    
    # 数据清洗
    df_clean = df.dropna() \
                .filter(col("age") > 0) \
                .withColumn("salary", col("salary").cast(DoubleType()))
    
    # 数据分析
    stats = df_clean.groupBy("department") \
                   .agg({"salary": "avg", "age": "avg"}) \
                   .orderBy(col("avg(salary)").desc())
    
    # 保存结果
    stats.write.mode("overwrite").parquet("output/stats.parquet")
    
    return stats

# 运行分析
result = process_large_csv()
result.show()
```

### 与 Pandas 集成
```python
# PySpark DataFrame 转 Pandas
pandas_df = spark_df.toPandas()

# Pandas DataFrame 转 PySpark 
spark_df = spark.createDataFrame(pandas_df)

# 使用 Pandas UDF（用户定义函数）
from pyspark.sql.functions import pandas_udf
from pyspark.sql.types import DoubleType
import pandas as pd

@pandas_udf(returnType=DoubleType())
def multiply_func(a: pd.Series, b: pd.Series) -> pd.Series:
    return a * b

# 使用 Pandas UDF
df_with_product = df.withColumn("product", multiply_func(col("Age"), col("Salary")))
```

## 10. 最佳实践

### 1. 合理使用 DataFrame API 而不是 RDD
```python
# 推荐: 使用 DataFrame API
df_result = df.filter(col("age") > 25).select("name", "age")

# 避免: 过度使用 RDD 操作
rdd_result = df.rdd.filter(lambda row: row.age > 25).map(lambda row: (row.name, row.age))
```

### 2. 避免使用 collect() 在大数据集上
```python
# 危险: 可能导致内存溢出
all_data = df.collect()

# 推荐: 使用 take() 或 limit()
sample_data = df.take(100)
limited_data = df.limit(1000).collect()
```

### 3. 优化连接操作
```python
# 优化前: 大表连接大表
result = large_df1.join(large_df2, "common_key")

# 优化后: 使用广播小表
from pyspark.sql.functions import broadcast
result = broadcast(small_df).join(large_df, "common_key")
```

## 11. 调试与监控

### 查看执行计划
```python
# 查看物理执行计划
df.explain()

# 查看详细执行计划
df.explain("formatted")
```

### 监控应用
```python
# 通过 Spark UI 监控应用
# 默认地址: http://localhost:4040

# 在代码中获取执行信息
spark.sparkContext.statusTracker().getActiveJobIds()
```

## 12. 总结

PySpark 为 Python 开发者提供了处理大规模数据的强大工具。通过 DataFrame API、SQL 支持、机器学习库等功能，可以高效地进行大数据处理和分析。掌握 PySpark 的核心概念和最佳实践，对于大数据开发至关重要。