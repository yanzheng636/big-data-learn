# Docker 实践练习

## 练习1：构建一个简单的 Web 应用镜像

### 目标
创建一个包含 Nginx Web 服务器的 Docker 镜像，并部署一个简单的静态页面。

### 步骤

1. 创建项目目录：
```bash
mkdir nginx-docker
cd nginx-docker
```

2. 创建一个简单的 HTML 页面 `index.html`：
```html
<!DOCTYPE html>
<html>
<head>
    <title>Docker Practice</title>
</head>
<body>
    <h1>Hello from Docker Container!</h1>
    <p>This is a simple web page served by Nginx in Docker.</p>
</body>
</html>
```

3. 创建 Dockerfile：
```dockerfile
# 使用官方 Nginx 镜像作为基础镜像
FROM nginx:alpine

# 将本地的 index.html 复制到 Nginx 的默认页面目录
COPY index.html /usr/share/nginx/html/

# 暴露 80 端口
EXPOSE 80

# Nginx 会作为前台进程运行，无需额外 CMD
```

4. 构建镜像：
```bash
docker build -t nginx-docker-app .
```

5. 运行容器：
```bash
docker run -d -p 8080:80 --name my-nginx nginx-docker-app
```

6. 访问应用：
打开浏览器访问 `http://localhost:8080`

7. 清理：
```bash
docker stop my-nginx
docker rm my-nginx
```

## 练习2：使用 Docker Compose 部署多容器应用

### 目标
创建一个包含 Redis 和 Web 应用的多容器应用。

### 步骤

1. 创建项目目录：
```bash
mkdir redis-web-app
cd redis-web-app
```

2. 创建 Python 应用 `app.py`：
```python
from flask import Flask
import redis
import os

app = Flask(__name__)
redis_host = os.environ.get('REDIS_HOST', 'localhost')
redis_client = redis.Redis(host=redis_host, port=6379, db=0)

@app.route('/')
def index():
    # 增加计数器
    count = redis_client.incr('counter')
    return f'<h1>访问次数: {count}</h1>'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

3. 创建 `requirements.txt`：
```
Flask==2.0.1
redis==3.5.3
```

4. 创建 `Dockerfile`：
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

5. 创建 `docker-compose.yml`：
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - REDIS_HOST=redis
    depends_on:
      - redis
    volumes:
      - .:/app
    command: python app.py

  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
```

6. 启动应用：
```bash
docker-compose up --build
```

7. 访问应用：
打开浏览器访问 `http://localhost:5000`，刷新页面查看计数器增加。

8. 停止应用：
```bash
docker-compose down
```

## 练习3：多阶段构建优化镜像

### 目标
使用多阶段构建创建一个更小的 Node.js 应用镜像。

### 步骤

1. 创建项目目录：
```bash
mkdir multi-stage-node
cd multi-stage-node
```

2. 创建 `package.json`：
```json
{
  "name": "multi-stage-node",
  "version": "1.0.0",
  "main": "index.js",
  "scripts": {
    "start": "node index.js"
  },
  "dependencies": {
    "express": "^4.17.1"
  }
}
```

3. 创建 `index.js`：
```javascript
const express = require('express');
const app = express();
const PORT = process.env.PORT || 3000;

app.get('/', (req, res) => {
  res.json({ message: 'Hello from multi-stage build!' });
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
```

4. 创建传统的 Dockerfile（不推荐）：
```dockerfile
FROM node:14

WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
EXPOSE 3000
CMD ["npm", "start"]
```

5. 创建优化的多阶段 Dockerfile：
```dockerfile
# 构建阶段
FROM node:14 AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

# 运行阶段
FROM node:14-alpine
WORKDIR /app
COPY --from=builder /app/node_modules ./node_modules
COPY . .
EXPOSE 3000
CMD ["npm", "start"]
```

6. 构建并比较镜像大小：
```bash
# 构建传统镜像
docker build -f Dockerfile.traditional -t traditional-app .

# 构建多阶段镜像
docker build -f Dockerfile.multistage -t multistage-app .

# 比较镜像大小
docker images | grep -E "(traditional-app|multistage-app)"
```

## 练习4：使用数据卷进行数据持久化

### 目标
创建一个带有持久化数据的 MySQL 容器。

### 步骤

1. 创建目录结构：
```bash
mkdir mysql-persistent
cd mysql-persistent
```

2. 创建 `docker-compose.yml`：
```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: rootpassword
      MYSQL_DATABASE: myapp
      MYSQL_USER: user
      MYSQL_PASSWORD: password
    ports:
      - "3306:3306"
    volumes:
      # 持久化 MySQL 数据
      - mysql_data:/var/lib/mysql
      # 可选：挂载自定义配置文件
      # - ./my.cnf:/etc/mysql/conf.d/custom.cnf

volumes:
  mysql_data:
```

3. 启动服务：
```bash
docker-compose up -d
```

4. 连接到 MySQL 并创建测试数据：
```bash
docker exec -it mysql-persistent_mysql_1 mysql -u user -p myapp
# 输入密码: password
```

5. 创建测试表和数据：
```sql
CREATE TABLE test_table (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO test_table (name) VALUES ('Test Data 1'), ('Test Data 2');
```

6. 验证数据持久性：
```bash
# 停止服务
docker-compose down

# 重新启动服务
docker-compose up -d

# 连接到 MySQL，验证数据是否仍然存在
docker exec -it mysql-persistent_mysql_1 mysql -u user -p myapp
# 输入密码: password
# 然后执行: SELECT * FROM test_table;
```

## 练习5：构建安全的 Docker 镜像

### 目标
创建一个使用非 root 用户的安全 Docker 镜像。

### 步骤

1. 创建项目目录：
```bash
mkdir secure-docker
cd secure-docker
```

2. 创建简单的 Python 应用 `app.py`：
```python
import time
import socket

def main():
    hostname = socket.gethostname()
    print(f"Application running on container: {hostname}")
    
    while True:
        print("Application is running...")
        time.sleep(10)

if __name__ == "__main__":
    main()
```

3. 创建安全的 Dockerfile：
```dockerfile
FROM python:3.9-slim

# 创建应用用户和组
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

# 设置工作目录
WORKDIR /app

# 复制应用文件
COPY app.py .

# 更改文件所有者
RUN chown -R appuser:appgroup /app

# 切换到非 root 用户
USER appuser

# 运行应用
CMD ["python", "app.py"]
```

4. 构建镜像：
```bash
docker build -t secure-app .
```

5. 运行容器并验证用户：
```bash
docker run --rm -d --name secure-container secure-app
docker exec -it secure-container whoami  # 应该输出: appuser
docker exec -it secure-container ps aux  # 验证进程以 appuser 运行
```

6. 清理：
```bash
docker stop secure-container
```

## 练习6：使用 Docker 网络连接多个容器

### 目标
创建自定义网络并连接多个容器。

### 步骤

1. 创建项目目录：
```bash
mkdir docker-networking
cd docker-networking
```

2. 创建 `docker-compose.yml`：
```yaml
version: '3.8'

services:
  web:
    image: nginx:alpine
    ports:
      - "8080:80"
    networks:
      - app-network

  api:
    image: python:3.9-slim
    command: |
      sh -c "
        echo 'from http.server import HTTPServer, SimpleHTTPRequestHandler
        server = HTTPServer(("0.0.0.0", 8000), SimpleHTTPRequestHandler)
        server.serve_forever()" > server.py &&
        python server.py
      "
    ports:
      - "8000:8000"
    networks:
      - app-network

networks:
  app-network:
    driver: bridge
```

3. 启动服务：
```bash
docker-compose up -d
```

4. 验证容器间通信：
```bash
# 进入 web 容器
docker exec -it docker-networking_web_1 sh

# 在容器内尝试连接到 api 服务
ping api  # 使用服务名作为主机名
curl http://api:8000  # 访问 API 服务
```

5. 停止服务：
```bash
docker-compose down
```

## 练习总结

通过这些练习，你应该已经掌握了：

1. Dockerfile 的基本编写
2. 多阶段构建的优势
3. Docker Compose 的使用
4. 数据持久化方法
5. 镜像安全最佳实践
6. Docker 网络配置

继续实践和探索更多 Docker 高级功能！