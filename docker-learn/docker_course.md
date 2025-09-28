# Docker 学习课件

## 目录
1. [Docker 简介](#docker-简介)
2. [Docker 安装与配置](#docker-安装与配置)
3. [Docker 基本概念](#docker-基本概念)
4. [Docker 命令详解](#docker-命令详解)
5. [Dockerfile 详解](#dockerfile-详解)
6. [Docker Compose](#docker-compose)
7. [Docker 最佳实践](#docker-最佳实践)
8. [实战案例](#实战案例)
9. [常见问题与解决方案](#常见问题与解决方案)

## Docker 简介

Docker 是一个开源的应用容器引擎，基于 Go 语言并遵从 Apache2.0 协议开源。Docker 可以让开发者打包他们的应用以及依赖包到一个轻量级、可移植的容器中，然后发布到任何流行的 Linux 机器上，也可以实现虚拟化。

### Docker 的优势
- 快速、一致的交付应用程序
- 响应式部署和扩展
- 在同一硬件上运行更多工作负载
- 轻量级虚拟化，资源占用少

## Docker 安装与配置

### macOS 安装
```bash
# 使用 Homebrew 安装 Docker
brew install --cask docker
```

### Ubuntu 安装
```bash
# 更新包索引
sudo apt-get update

# 允许在非安全模式中使用 HTTPS
sudo apt-get install \
    apt-transport-https \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# 添加 Docker 官方 GPG 密钥
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# 添加稳定版仓库
echo \
  "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 安装 Docker Engine
sudo apt-get update
sudo apt-get install docker-ce docker-ce-cli containerd.io
```

### 验证安装
```bash
docker --version
docker run hello-world
```

## Docker 基本概念

### 镜像 (Image)
- Docker 镜像是一个轻量级的、独立的、可执行的软件包
- 包含运行应用程序所需的一切：代码、运行时、库、环境变量和配置文件
- 镜像是不可变的

### 容器 (Container)
- 容器是镜像的运行实例
- 可以启动、开始、停止、移动和删除
- 容器是临时的，除非特别配置

### 仓库 (Repository)
- 用于存储镜像的中央位置
- Docker Hub 是官方的公共仓库
- 也可以搭建私有仓库

### Dockerfile
- 一个文本文件，包含用来构建镜像的指令
- 每条指令构建一层镜像
- 用于自动化镜像构建

## Docker 命令详解

### 基础命令
```bash
# 查看 Docker 版本
docker version

# 查看 Docker 系统信息
docker info

# 查看 Docker 帮助
docker --help
```

### 镜像相关命令
```bash
# 拉取镜像
docker pull <image_name>

# 列出本地镜像
docker images

# 删除镜像
docker rmi <image_id>

# 构建镜像
docker build -t <image_name> .

# 查看镜像历史
docker history <image_id>

# 给镜像打标签
docker tag <source_image> <target_image>

# 推送镜像到仓库
docker push <image_name>
```

### 容器相关命令
```bash
# 运行容器
docker run [OPTIONS] IMAGE [COMMAND] [ARG...]

# 运行并进入容器
docker run -it <image_name> /bin/bash

# 后台运行容器
docker run -d <image_name>

# 运行容器并映射端口
docker run -p <host_port>:<container_port> <image_name>

# 运行容器并挂载卷
docker run -v <host_path>:<container_path> <image_name>

# 列出运行中的容器
docker ps

# 列出所有容器（包括停止的）
docker ps -a

# 停止容器
docker stop <container_id>

# 启动已停止的容器
docker start <container_id>

# 重启容器
docker restart <container_id>

# 删除容器
docker rm <container_id>

# 强制删除正在运行的容器
docker rm -f <container_id>

# 进入运行中的容器
docker exec -it <container_id> /bin/bash

# 查看容器日志
docker logs <container_id>

# 查看容器实时日志
docker logs -f <container_id>

# 查看容器资源使用情况
docker stats <container_id>
```

### 其他常用命令
```bash
# 查看容器详细信息
docker inspect <container_id>

# 在容器内执行命令
docker exec <container_id> <command>

# 复制文件到容器
docker cp <local_file> <container_id>:<path>

# 从容器复制文件到本地
docker cp <container_id>:<path> <local_file>
```

## Dockerfile 详解

Dockerfile 是一个文本文件，其中包含构建镜像所需的所有命令。Docker 读取 Dockerfile 并根据其中的指令构建镜像。

### Dockerfile 指令详解

#### FROM
指定基础镜像，必须是 Dockerfile 中的第一条指令。

```dockerfile
FROM ubuntu:20.04
FROM node:14
FROM python:3.9-slim
```

#### MAINTAINER (已废弃，推荐使用LABEL)
指定维护者信息。

```dockerfile
MAINTAINER name@email.com
```

#### LABEL
为镜像添加元数据。

```dockerfile
LABEL version="1.0"
LABEL description="This is a sample application"
LABEL maintainer="name@email.com"
```

#### RUN
在镜像构建过程中执行命令。

```dockerfile
RUN apt-get update && apt-get install -y \
    package1 \
    package2 \
    && rm -rf /var/lib/apt/lists/*
```

#### CMD
指定容器启动时执行的命令。

```dockerfile
CMD ["executable", "param1", "param2"]
CMD ["python", "app.py"]
```

#### ENTRYPOINT
配置容器启动时运行的命令，不会被 docker run 命令行参数覆盖。

```dockerfile
ENTRYPOINT ["executable", "param1", "param2"]
```

#### COPY
从构建上下文目录中复制文件或目录到镜像中。

```dockerfile
COPY src/ /app/
COPY file.txt /app/file.txt
```

#### ADD
更高级的复制指令，支持自动解压和远程 URL。

```dockerfile
ADD src/ /app/
ADD file.tar.gz /app/
```

#### ENV
设置环境变量。

```dockerfile
ENV NODE_ENV production
ENV PORT 3000
```

#### EXPOSE
声明容器运行时监听的端口。

```dockerfile
EXPOSE 80
EXPOSE 3000
```

#### VOLUME
创建挂载点，用于数据持久化。

```dockerfile
VOLUME ["/data"]
VOLUME ["/var/lib/mysql"]
```

#### WORKDIR
设置工作目录，后续指令（RUN、CMD、ENTRYPOINT、COPY、ADD）都会在这个目录下执行。

```dockerfile
WORKDIR /app
```

#### USER
指定执行后续指令的用户。

```dockerfile
USER daemon
```

#### ARG
定义构建参数，可以在构建时传入值。

```dockerfile
ARG VERSION
RUN echo $VERSION
```

#### ONBUILD
为镜像添加触发器，当基于该镜像构建其他镜像时执行。

```dockerfile
ONBUILD ADD . /app/src
```

### Dockerfile 最佳实践

#### 多阶段构建
```dockerfile
# 第一阶段：构建阶段
FROM golang:1.16 AS builder
WORKDIR /app
COPY . .
RUN go build -o myapp .

# 第二阶段：运行阶段
FROM alpine:latest
RUN apk --no-cache add ca-certificates
WORKDIR /root/
COPY --from=builder /app/myapp .
CMD ["./myapp"]
```

#### 示例 Dockerfile - Node.js 应用
```dockerfile
# 使用官方 Node.js 运行时作为基础镜像
FROM node:14-alpine

# 设置工作目录
WORKDIR /app

# 复制 package.json 和 package-lock.json (如果存在)
COPY package*.json ./

# 安装依赖
RUN npm ci --only=production

# 复制应用程序源代码
COPY . .

# 暴露端口
EXPOSE 3000

# 设置环境变量
ENV NODE_ENV=production

# 定义启动命令
CMD ["npm", "start"]
```

#### 示例 Dockerfile - Python 应用
```dockerfile
# 使用官方 Python 运行时作为基础镜像
FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 复制 requirements 文件
COPY requirements.txt .

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用程序源代码
COPY . .

# 设置环境变量
ENV FLASK_APP=app.py

# 暴露端口
EXPOSE 5000

# 定义启动命令
CMD ["python", "app.py"]
```

#### 示例 Dockerfile - Java 应用
```dockerfile
# 使用 OpenJDK 作为基础镜像
FROM openjdk:11-jre-slim

# 设置工作目录
WORKDIR /app

# 复制 jar 文件
COPY target/myapp.jar app.jar

# 暴露端口
EXPOSE 8080

# 启动应用
CMD ["java", "-jar", "app.jar"]
```

### 构建镜像
```bash
# 构建镜像并指定标签
docker build -t myapp:v1.0 .

# 使用特定 Dockerfile
docker build -f Dockerfile.prod -t myapp:prod .

# 构建时传递参数
docker build --build-arg VERSION=1.0 -t myapp .
```

## Docker Compose

Docker Compose 是一个用于定义和运行多容器 Docker 应用程序的工具。

### 安装 Docker Compose

Docker Desktop for Mac 和 Windows 已经包含了 Docker Compose，无需单独安装。

在 Linux 上安装：
```bash
sudo curl -L "https://github.com/docker/compose/releases/download/1.29.2/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### docker-compose.yml 文件结构

```yaml
version: '3.8'  # 指定 Compose 文件版本

services:  # 定义服务
  web:  # 服务名称
    build: .  # 构建镜像的上下文
    ports:
      - "5000:5000"  # 端口映射
    volumes:
      - .:/code  # 卷挂载
    environment:  # 环境变量
      - DEBUG=1

  redis:  # 另一个服务
    image: redis:alpine  # 使用现成的镜像
```

### 常用指令详解

#### version
指定 Docker Compose 文件版本。

```yaml
version: '3.8'
```

#### services
定义服务，即容器。

```yaml
services:
  service1:
    image: nginx
  service2:
    build: .
```

#### build
指定构建镜像的上下文和 Dockerfile。

```yaml
build:
  context: .
  dockerfile: Dockerfile.prod
```

#### image
指定使用的基础镜像。

```yaml
image: nginx:latest
image: mysql:5.7
```

#### ports
定义端口映射。

```yaml
ports:
  - "80:80"          # 宿主机端口:容器端口
  - "8080:8080"
```

#### volumes
定义数据卷。

```yaml
volumes:
  - ./data:/data     # 宿主机目录:容器目录
  - db_data:/var/lib/mysql  # 命名卷
```

#### environment
设置环境变量。

```yaml
environment:
  - MYSQL_ROOT_PASSWORD=secret
  - NODE_ENV=production
```

#### env_file
从文件加载环境变量。

```yaml
env_file:
  - .env
  - .env.local
```

#### depends_on
定义服务之间的依赖关系。

```yaml
depends_on:
  - database
  - cache
```

#### networks
定义网络。

```yaml
networks:
  - frontend
  - backend
```

#### command
覆盖容器启动时的命令。

```yaml
command: python app.py
```

#### links
连接其他服务（已废弃，推荐使用 networks）。

```yaml
links:
  - database
```

#### restart
设置重启策略。

```yaml
restart: always
restart: on-failure
restart: unless-stopped
```

### Docker Compose 命令

```bash
# 启动所有服务
docker-compose up

# 后台启动所有服务
docker-compose up -d

# 停止并删除容器、网络、镜像
docker-compose down

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs

# 查看特定服务日志
docker-compose logs web

# 重启服务
docker-compose restart

# 扩展服务实例数量
docker-compose up --scale web=3

# 在特定服务中执行命令
docker-compose exec web /bin/bash

# 重新构建服务镜像
docker-compose build

# 只构建特定服务
docker-compose build web

# 停止服务
docker-compose stop

# 启动已停止的服务
docker-compose start
```

### 实际案例：Web 应用 + Redis + MySQL

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - .:/code
    environment:
      - DATABASE_URL=mysql://user:password@mysql:3306/mydb
      - REDIS_URL=redis://redis:6379
    depends_on:
      - mysql
      - redis

  mysql:
    image: mysql:5.7
    environment:
      MYSQL_ROOT_PASSWORD: rootpassword
      MYSQL_DATABASE: mydb
      MYSQL_USER: user
      MYSQL_PASSWORD: password
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql

  redis:
    image: redis:alpine
    ports:
      - "6379:6379"

volumes:
  mysql_data:
```

### 实际案例：Nginx + Node.js + MongoDB

```yaml
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - nodejs

  nodejs:
    build: ./node-app
    expose:
      - "3000"
    environment:
      - MONGO_URL=mongodb://mongo:27017/myapp
    depends_on:
      - mongo

  mongo:
    image: mongo:4.4
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db

volumes:
  mongo_data:
```

## Docker 网络

Docker 提供了多种网络驱动来满足不同应用的需求。

### 网络类型

1. **Bridge**: 默认网络驱动，用于单主机上的容器通信
2. **Host**: 移除容器和 Docker 主机之间的网络隔离
3. **Overlay**: 用于连接多个 Docker 守护进程
4. **Macvlan**: 为容器分配 MAC 地址
5. **None**: 禁用所有网络

### 网络命令

```bash
# 列出网络
docker network ls

# 创建网络
docker network create mynetwork

# 查看网络详情
docker network inspect mynetwork

# 删除网络
docker network rm mynetwork

# 连接容器到网络
docker network connect mynetwork mycontainer

# 断开容器与网络的连接
docker network disconnect mynetwork mycontainer
```

## Docker 数据管理

### 数据卷 (Volumes)
- 推荐的方式，完全由 Docker 管理
- 存储在主机的文件系统中

```bash
# 创建数据卷
docker volume create myvolume

# 查看数据卷
docker volume ls

# 查看数据卷详情
docker volume inspect myvolume

# 删除数据卷
docker volume rm myvolume

# 删除未使用的数据卷
docker volume prune
```

### 绑定挂载 (Bind Mounts)
- 将主机目录直接挂载到容器中
- 完全由用户管理

```bash
# 使用绑定挂载运行容器
docker run -v /host/path:/container/path myapp
```

## Docker 安全

### 安全最佳实践

1. **使用非 root 用户**
```dockerfile
FROM alpine
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
USER appuser
```

2. **定期更新基础镜像**
```dockerfile
FROM ubuntu:20.04  # 明确指定版本，便于更新
RUN apt-get update && apt-get upgrade -y
```

3. **使用 .dockerignore 文件**
```
.git
.gitignore
README.md
Dockerfile
.dockerignore
```

4. **镜像扫描**
```bash
# 使用 Docker Scout 扫描镜像
docker scout cves myimage:latest
```

5. **运行时安全**
```bash
# 使用安全选项运行容器
docker run --security-opt no-new-privileges myapp
```

## Docker 最佳实践

### 镜像优化

1. **使用 .dockerignore**
2. **选择合适的基础镜像（如 alpine）**
3. **多阶段构建**
4. **合并 RUN 指令**
5. **清理不必要的文件**

```dockerfile
# 不好的例子
FROM node:14
COPY . .
RUN npm install
RUN npm run build

# 更好的例子
FROM node:14-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build

FROM node:14-alpine
WORKDIR /app
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/package*.json ./
CMD ["node", "dist/index.js"]
```

### 容器安全

1. **使用非 root 用户运行容器**
2. **最小化镜像大小**
3. **定期更新镜像**
4. **使用镜像扫描工具**
5. **限制容器资源**

## 实战案例

### 案例1：部署 Node.js Web 应用

创建项目结构：
```
node-app/
├── Dockerfile
├── docker-compose.yml
├── package.json
├── app.js
└── .dockerignore
```

**Dockerfile:**
```dockerfile
FROM node:14-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci --only=production

COPY . .

EXPOSE 3000

USER node

CMD ["npm", "start"]
```

**package.json:**
```json
{
  "name": "node-app",
  "version": "1.0.0",
  "scripts": {
    "start": "node app.js"
  },
  "dependencies": {
    "express": "^4.17.1"
  }
}
```

**app.js:**
```javascript
const express = require('express');
const app = express();
const PORT = process.env.PORT || 3000;

app.get('/', (req, res) => {
  res.json({ message: 'Hello from Docker!' });
});

app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});
```

**.dockerignore:**
```
node_modules
npm-debug.log
.git
.gitignore
README.md
.env
```

**docker-compose.yml:**
```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "3000:3000"
    environment:
      - NODE_ENV=production
    restart: unless-stopped
```

### 案例2：部署 Python Flask 应用 + MySQL

项目结构：
```
flask-app/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── app.py
└── .dockerignore
```

**Dockerfile:**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

**requirements.txt:**
```
Flask==2.0.1
PyMySQL==1.0.2
```

**app.py:**
```python
from flask import Flask
import os

app = Flask(__name__)

@app.route('/')
def hello():
    return 'Hello from Flask with Docker!'

@app.route('/health')
def health():
    return {'status': 'healthy'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - DB_HOST=mysql
      - DB_USER=root
      - DB_PASSWORD=password
    depends_on:
      - mysql
    restart: unless-stopped

  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: password
      MYSQL_DATABASE: flaskapp
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
    restart: unless-stopped

volumes:
  mysql_data:
```

## 常见问题与解决方案

### 问题1：Docker 容器无法访问外部网络
**解决方案：**
```bash
# 检查 Docker 网络
docker network ls
# 重启 Docker 服务
```

### 问题2：Docker 镜像过大
**解决方案：**
- 使用多阶段构建
- 使用 Alpine 镜像
- 合并 RUN 指令
- 清理不必要的文件

### 问题3：权限问题
**解决方案：**
- 使用适当的用户运行容器
- 检查文件权限
- 使用用户映射

### 问题4：端口冲突
**解决方案：**
```bash
# 检查端口占用
netstat -tlnp | grep :port_number
# 更改映射端口
docker run -p 8080:80 myapp
```

### 问题5：数据持久化问题
**解决方案：**
```bash
# 使用命名卷
docker volume create myvolume
docker run -v myvolume:/data myapp

# 使用绑定挂载
docker run -v /host/path:/container/path myapp
```

## Docker 高级主题

### Docker Swarm
Docker Swarm 是 Docker 的原生集群和调度工具。

### Docker Registry
私有镜像仓库的搭建和管理。

### Docker Monitoring
使用 Prometheus、Grafana 等工具监控 Docker 容器。

### Docker Logging
日志收集和管理策略。

## 总结

Docker 是现代软件开发和部署的重要工具，通过本课程的学习，你应该已经掌握了：

1. Docker 的基本概念和原理
2. Dockerfile 的编写和优化
3. Docker Compose 的使用
4. 网络和数据管理
5. 安全最佳实践
6. 实战部署经验

持续实践和探索更多高级功能将帮助你更好地利用 Docker 的强大功能。