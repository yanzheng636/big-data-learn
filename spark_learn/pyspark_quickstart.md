# PySpark 快速入门与学习路径

## 目录
1. [环境准备](#环境准备)
2. [快速开始](#快速开始)
3. [学习路径](#学习路径)
4. [核心概念速览](#核心概念速览)
5. [常用操作速查](#常用操作速查)
6. [最佳实践摘要](#最佳实践摘要)

## 环境准备

### 安装 PySpark
```bash
pip install pyspark
```

### 验证安装
```python
from pyspark.sql import SparkSession

# 创建 SparkSession
spark = SparkSession.builder \
    .appName("Quick Start") \
    .getOrCreate()

print("PySpark 安装成功！")
print(f"Spark 版本: {spark.version}")

spark.stop()
```

## 快速开始

### 1. 基础 DataFrame 操作
```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *

spark = SparkSession.builder.appName("Quick Start Example").getOrCreate()

# 创建示例数据
data = [("Alice", 25, "Engineer", 70000),
        ("Bob", 30, "Manager", 80000),
        ("Charlie", 35, "Analyst", 65000)]
columns = ["Name", "Age", "Job", "Salary"]

df = spark.createDataFrame(data, columns)

# 基础操作
print("原始数据:")
df.show()

print("筛选数据 (年龄 > 28):")
df.filter(col("Age") > 28).show()

print("按薪资排序:")
df.orderBy(desc("Salary")).show()

print("添加新列:")
df.withColumn("Bonus", col("Salary") * 0.1).show()

print("聚合统计:")
df.agg(avg("Salary").alias("AvgSalary"),
       max("Age").alias("MaxAge")).show()

spark.stop()
```

### 2. 常见数据处理任务
```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *

spark = SparkSession.builder.appName("Common Tasks").getOrCreate()

# 数据清洗示例
data = [("Alice", 25, "Engineer", 70000),
        ("Bob", None, "Manager", None),  # 包含空值
        ("Charlie", 35, "Analyst", 65000),
        (None, 40, "Director", 90000)]   # 包含空值

df = spark.createDataFrame(data, ["Name", "Age", "Job", "Salary"])

# 处理空值
clean_df = df.na.fill({
    "Age": 30,      # Age 用 30 填充
    "Salary": 50000 # Salary 用 50000 填充
}).na.fill({
    "Name": "Unknown",  # Name 用 "Unknown" 填充
    "Job": "General"    # Job 用 "General" 填充
})

print("清洗后的数据:")
clean_df.show()

# 字符串操作
df_with_ops = clean_df.withColumn("NameUpper", upper(col("Name"))) \
                     .withColumn("NameLength", length(col("Name"))) \
                     .withColumn("JobCategory", 
                                when(col("Job").contains("Manager"), "Management")
                                .when(col("Job").contains("Engineer"), "Technical")
                                .otherwise("Other"))

print("字符串操作结果:")
df_with_ops.show()

spark.stop()
```

## 学习路径

### 初学者路径
1. **基础语法** - DataFrame 创建、选择、过滤
2. **基本转换** - withColumn、select、filter
3. **聚合操作** - groupBy、agg、count
4. **数据类型** - 基本数据类型使用

### 中级路径
1. **复杂转换** - 窗口函数、UDF、连接操作
2. **性能优化** - 分区、缓存、广播
3. **数据源** - 读写不同格式数据
4. **错误处理** - 异常处理和数据验证

### 高级路径
1. **机器学习** - MLlib、特征工程、模型训练
2. **流处理** - Structured Streaming
3. **调优技巧** - 深度性能优化
4. **生产部署** - 集群配置、监控

## 核心概念速览

### 1. SparkSession 和 DataFrame
```python
# SparkSession - PySpark 2.0+ 的入口点
spark = SparkSession.builder.appName("AppName").getOrCreate()

# DataFrame - 分布式数据集
df = spark.createDataFrame(data, schema)
```

### 2. 弹性分布式数据集 (RDD) vs DataFrame
- **RDD**: 低级 API，灵活但性能优化需要手动
- **DataFrame**: 高级 API，内置优化，SQL 风格

### 3. 延迟执行 (Lazy Evaluation)
```python
# 转换操作是延迟的
df1 = df.filter(col("age") > 25)  # 不会立即执行
df2 = df1.select("name", "age")   # 不会立即执行

# 行动操作触发执行
result = df2.count()  # 现在才开始执行整个转换链
```

### 4. 分区
```python
# 分区影响并行度和性能
df = df.repartition(10, "column_name")  # 重新分区
df = df.coalesce(5)  # 减少分区数
```

## 常用操作速查

### DataFrame 创建
```python
# 从列表创建
df = spark.createDataFrame(data_list, ["col1", "col2"])

# 从字典列表创建
df = spark.createDataFrame(dict_list)

# 从文件创建
df = spark.read.csv("file.csv", header=True)
df = spark.read.parquet("file.parquet")
df = spark.read.json("file.json")
```

### 基本操作
```python
# 选择列
df.select("col1", "col2")
df.select(col("col1"), col("col2") * 2)

# 过滤
df.filter(col("col1") > 100)
df.filter("col1 > 100")  # SQL 风格

# 排序
df.orderBy("col1")
df.orderBy(desc("col1"))

# 添加列
df.withColumn("new_col", col("col1") * 2)

# 重命名列
df.withColumnRenamed("old_name", "new_name")
```

### 聚合操作
```python
# 基础聚合
df.agg(avg("salary"), max("age"), count("*"))

# 分组聚合
df.groupBy("category").agg(
    avg("value").alias("avg_value"),
    sum("amount").alias("total_amount")
)
```

### 连接操作
```python
# 基本连接
df1.join(df2, "common_column", "inner")
df1.join(df2, ["col1", "col2"], "left")

# 条件连接
df1.join(df2, df1.id == df2.id, "inner")
```

### 窗口函数
```python
from pyspark.sql.window import Window

# 定义窗口规范
window_spec = Window.partitionBy("category").orderBy("date")

# 使用窗口函数
df.withColumn("rank", rank().over(window_spec))
df.withColumn("cumsum", sum("value").over(window_spec))
```

## 最佳实践摘要

### 1. 性能优化
```python
# 优先级排序的优化技巧

# 1. 选择合适的文件格式
# Parquet > JSON > CSV (性能)

# 2. 智能分区
df = df.repartition("key_column")  # 为连接操作优化

# 3. 缓存频繁使用的数据
df.cache()  # 或使用 persist() 选择存储级别

# 4. 谓词下推
spark.read.parquet("path").filter(col("date") > "2023-01-01")  # 在读取时过滤

# 5. 列裁剪
spark.read.parquet("path").select("needed_cols")  # 只读取需要的列
```

### 2. 内存管理
```python
from pyspark.storagelevel import StorageLevel

# 选择合适的缓存级别
df.persist(StorageLevel.MEMORY_AND_DISK_SER)  # 序列化存储，节省内存
df.persist(StorageLevel.MEMORY_ONLY)          # 纯内存存储，速度快
df.persist(StorageLevel.DISK_ONLY)            # 纯磁盘存储，节省内存
```

### 3. 数据处理
```python
# 安全的类型转换
df.withColumn("num_col", col("str_col").cast(IntegerType()))

# 避免倾斜
df.withColumn("salt", (rand() * 100).cast(IntegerType()))

# 使用广播连接小表
from pyspark.sql.functions import broadcast
large_df.join(broadcast(small_df), "key")
```

### 4. 错误处理
```python
# 空值处理
df.na.fill(value_dict)  # 填充空值
df.na.drop()           # 删除空值行

# 安全计算
df.withColumn("safe_calc", 
     when(col("denominator") != 0, col("numerator") / col("denominator"))
     .otherwise(0))
```

## 学习资源

本 PySpark 学习包包含以下资源：

1. **pyspark_comprehensive_guide.md** - 完整的学习指南，从入门到专家
2. **pyspark_practical_exercises.md** - 实践练习，循序渐进的练习题目
3. **pyspark_reference_guide.md** - 参考指南，模式和最佳实践
4. **pyspark_quickstart.md** - 本快速入门指南

建议学习顺序：
1. 先通读本快速入门指南
2. 实践 `pyspark_practical_exercises.md` 中的练习
3. 深入学习 `pyspark_comprehensive_guide.md` 的概念
4. 参考 `pyspark_reference_guide.md` 进行高级开发

现在你可以开始你的 PySpark 学习之旅了！