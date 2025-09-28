from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
from pyspark.ml.feature import VectorAssembler
from pyspark.sql.window import Window
from xgboost.spark import SparkXGBClassifier, SparkXGBRegressor


class SparkFeatureProcessor:
    def __init__(self, app_name: str):
        self.spark = (SparkSession.builder
                      .appName(app_name)
                      .master("local[*]")
                      .config("spark.jars", "./mysql-connector-java-8.0.20.jar")
                      .config("spark.sql.adaptive.enabled", "true")
                      .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer")
                      .enableHiveSupport()
                      .getOrCreate())
        self.spark.sparkContext.setLogLevel("WARN")

    def read_from_sql(self):
        data = self.spark.read.format("jdbc").options(
            url="xxx",
            driver="com.mysql.jdbc.Driver",
            dbtable="xxx",
            user="xxx",
            password="xxx"
        ).load()

    def read_from_parquet(self):
        df = self.spark.read.parquet("./coalesce")
        print(df.show())

    def DummyDataFrame(self):
        data = [("Alice", 25, "Engineer", 70000),
                ("Bob", 30, "Manager", 80000),
                ("Charlie", 35, "Analyst", 65000)]
        columns = ["Name", "Age", "Job", "Salary"]
        df = self.spark.createDataFrame(data, columns)
        df.show()
        df.filter(col("Age") > 28).show()
        df.orderBy(col("Age")).show()
        df.withColumn("Age_Plus_10", col("Age") + 10).show()
        df.agg(avg("Salary").alias("Average_Salary"), max("Age").alias("Max_Age")).show()
        data2 = [("Alice", 25, "Engineer", 70000),
                 ("Bob", None, "Manager", None),  # 包含空值
                 ("Charlie", 35, "Analyst", 65000),
                 (None, 40, "Director", 90000)]  # 包含空值
        df2 = self.spark.createDataFrame(data2, schema=StructType([
            StructField("Name", StringType(), True),
            StructField("Age", IntegerType(), True),
            StructField("Job", StringType(), True),
            StructField("Salary", IntegerType(), True)
        ]))
        df2.na.fill({"Name": "Unknown", "Job": "Unknown"}).na.fill({"Age": 0, "Salary": 0}).show()
        df1 = df.filter(col("Age") > 25)
        df3 = df1.select("Name", "Age")
        result = df2.count()
        print("满足条件的记录数:", result)
        window_spec = Window.partitionBy("Job").orderBy("Age")
        df4 = df2.withColumn("Age_Rank", rank().over(window_spec))
        df4.show()

        return df

    def feature_process(self, df: DataFrame):
        # 分区数据
        stages = []
        return df.filter(col("Age") > 25)


class SparkModelTrainer(SparkFeatureProcessor):
    def __init__(self, app_model, model_kwargs: dict):
        super().__init__(app_model)
        self.model_kwargs = model_kwargs
        self.model = None

    @staticmethod
    def _assembler_feature(df, inputs: List, output: str, label_name: str):
        vector_assembler = VectorAssembler(inputCols=inputs, outputCol=output)
        assembler = vector_assembler.transform(df).select(output, label_name)
        train_data, test_data = assembler.randomSplit([0.7, 0.3], seed=42)
        return train_data, test_data

    def build_model(self, model_param: dict):
        self.model_kwargs.update(model_param)
        if self.model_kwargs["objective"] == "reg:squarederror":
            model = SparkXGBRegressor(**self.model_kwargs)
        elif self.model_kwargs["objective"] == "binary:logistic":
            model = SparkXGBClassifier(**self.model_kwargs)
        else:
            raise ValueError("Invalid objective function")
        self.model = model

    def train(self):
        df = self.spark.read.csv("./coalesce")
        df = self.feature_process(df)
        train_data, test_data = self._assembler_feature(df, ["col1", "col2", "col3"], "features", "label")
        # 数据展示
        train_data.show()
        test_data.show()

        model = SparkXGBClassifier(

        )

    def model_save(self):
        self.model.save("./linear_regression.model")

def model_convert():
    """
    将训练好的模型转换为
    :return:
    """



if __name__ == '__main__':
    spark_trainer = SparkModelTrainer("FeatureProcessing", model_kwargs={
        "objective": "reg:squarederror",
        "num_round": 100,
        "max_depth": 5,
        "eta": 0.1,
        "subsample": 0.8,
    })
    spark_trainer.build_model({"colsample_bytree": 0.8, })
    spark_trainer.train()
