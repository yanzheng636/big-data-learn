# Docker 命令参考与最佳实践

## 常用 Docker 命令速查表

### 镜像相关命令
```bash
# 拉取镜像
docker pull <image_name>

# 查看本地镜像
docker images

# 删除镜像
docker rmi <image_id>

# 构建镜像
docker build -t <image_name> .

# 查看镜像历史
docker history <image_id>

# 标记镜像
docker tag <source_image> <target_image>

# 推送镜像到仓库
docker push <image_name>

# 清理未使用的镜像
docker image prune

# 清理所有未使用的镜像（包括悬空镜像）
docker image prune -a
```

### 容器相关命令
```bash
# 运行容器
docker run <image_name>

# 交互式运行容器
docker run -it <image_name> /bin/bash

# 后台运行容器
docker run -d <image_name>

# 端口映射
docker run -p <host_port>:<container_port> <image_name>

# 卷挂载
docker run -v <host_path>:<container_path> <image_name>

# 指定容器名称
docker run --name <container_name> <image_name>

# 查看运行中的容器
docker ps

# 查看所有容器
docker ps -a

# 停止容器
docker stop <container_id>

# 启动容器
docker start <container_id>

# 重启容器
docker restart <container_id>

# 删除容器
docker rm <container_id>

# 强制删除运行中的容器
docker rm -f <container_id>

# 进入运行中的容器
docker exec -it <container_id> /bin/bash

# 查看容器日志
docker logs <container_id>

# 实时查看容器日志
docker logs -f <container_id>

# 查看容器资源使用
docker stats <container_id>

# 查看容器详细信息
docker inspect <container_id>

# 限制容器资源
docker run -m 512m --cpus=1.0 <image_name>
```

### Docker Compose 相关命令
```bash
# 启动所有服务
docker-compose up

# 后台启动所有服务
docker-compose up -d

# 停止并删除服务
docker-compose down

# 重新构建服务
docker-compose up --build

# 查看服务状态
docker-compose ps

# 查看服务日志
docker-compose logs

# 查看特定服务日志
docker-compose logs <service_name>

# 重新启动服务
docker-compose restart

# 扩展服务实例
docker-compose up --scale <service_name>=3

# 在服务中执行命令
docker-compose exec <service_name> /bin/bash

# 重新构建特定服务
docker-compose build <service_name>
```

### 网络相关命令
```bash
# 列出网络
docker network ls

# 创建网络
docker network create <network_name>

# 删除网络
docker network rm <network_name>

# 查看网络详情
docker network inspect <network_name>

# 连接容器到网络
docker network connect <network_name> <container_name>

# 从网络断开容器
docker network disconnect <network_name> <container_name>
```

### 数据卷相关命令
```bash
# 列出数据卷
docker volume ls

# 创建数据卷
docker volume create <volume_name>

# 删除数据卷
docker volume rm <volume_name>

# 查看数据卷详情
docker volume inspect <volume_name>

# 清理未使用的数据卷
docker volume prune
```

## Dockerfile 指令参考

| 指令 | 说明 |
|------|------|
| FROM | 指定基础镜像 |
| RUN | 在镜像构建过程中执行命令 |
| CMD | 指定容器启动时执行的命令 |
| LABEL | 为镜像添加元数据 |
| EXPOSE | 声明容器运行时监听的端口 |
| ENV | 设置环境变量 |
| ADD | 复制文件到镜像（支持远程 URL 和自动解压） |
| COPY | 复制文件到镜像 |
| ENTRYPOINT | 配置容器启动时运行的命令 |
| VOLUME | 创建挂载点用于数据持久化 |
| USER | 指定执行后续指令的用户 |
| WORKDIR | 设置工作目录 |
| ARG | 定义构建参数 |
| ONBUILD | 为镜像添加触发器 |

## Docker Compose 配置参考

### 基础配置选项
```yaml
version: '3.8'

services:
  service_name:
    image: image_name
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "host_port:container_port"
    volumes:
      - host_path:container_path
    environment:
      - KEY=value
      - ANOTHER_KEY=another_value
    env_file:
      - .env
    command: override_command
    depends_on:
      - another_service
    restart: always
    networks:
      - network_name
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

networks:
  network_name:
    driver: bridge

volumes:
  volume_name:
```

### 重启策略
- `no`: 不重启（默认）
- `always`: 容器退出时总是重启
- `on-failure`: 只在容器非正常退出时重启
- `unless-stopped`: 容器退出时重启，但不会在 docker 守护进程停止时重启

## Docker 安全最佳实践

### 1. 使用非 root 用户
```dockerfile
FROM alpine
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
USER appuser
```

### 2. 最小化镜像
```dockerfile
# 使用更小的基础镜像
FROM node:14-alpine
FROM python:3.9-slim

# 在单个 RUN 指令中执行多个命令
RUN apt-get update && apt-get install -y \
    package1 \
    && rm -rf /var/lib/apt/lists/*
```

### 3. 使用 .dockerignore
```
.git
.gitignore
README.md
Dockerfile
.dockerignore
*.env
```

### 4. 限制容器资源
```bash
# 限制内存和 CPU
docker run -m 512m --cpus=1.0 myapp

# 限制文件系统大小
docker run --storage-opt size=12G myapp
```

### 5. 使用只读根文件系统
```bash
docker run --read-only myapp
```

### 6. 不要以特权模式运行
```bash
# 避免使用 --privileged 标志
docker run --privileged myapp  # 不安全！
```

## 性能优化技巧

### 1. 优化 Dockerfile 层缓存
```dockerfile
# 好的做法：先复制依赖文件，再复制源代码
COPY package*.json ./
RUN npm install
COPY . .

# 避免：每次代码更新都需要重新安装依赖
COPY . .
RUN npm install
```

### 2. 多阶段构建
```dockerfile
# 构建阶段
FROM golang:1.16 AS builder
WORKDIR /app
COPY . .
RUN go build -o myapp .

# 运行阶段
FROM alpine:latest
RUN apk --no-cache add ca-certificates
WORKDIR /root/
COPY --from=builder /app/myapp .
CMD ["./myapp"]
```

### 3. 合并 RUN 指令
```dockerfile
# 效率较低
RUN apt-get update
RUN apt-get install -y package1
RUN apt-get install -y package2

# 效率较高
RUN apt-get update && apt-get install -y \
    package1 \
    package2 \
    && rm -rf /var/lib/apt/lists/*
```

## 常见 Docker Compose 模式

### Web 应用 + 数据库
```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/mydb
    depends_on:
      - db

  db:
    image: postgres:13
    environment:
      POSTGRES_DB: mydb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### 负载均衡 + 多个实例
```yaml
version: '3.8'
services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf

  web:
    build: .
    scale: 3  # 使用 docker-compose up --scale web=3
    environment:
      - NODE_ENV=production
```

### 开发环境配置
```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "3000:3000"
    volumes:
      - .:/app  # 挂载代码目录用于热重载
      - /app/node_modules  # 避免覆盖容器中的 node_modules
    environment:
      - NODE_ENV=development
    command: npm run dev  # 开发模式启动命令
```

## Docker 故障排除指南

### 1. 容器无法启动
```bash
# 检查容器日志
docker logs <container_id>

# 查看容器详细信息
docker inspect <container_id>

# 进入容器调试
docker run -it --entrypoint /bin/bash <image_name>
```

### 2. 端口无法访问
```bash
# 检查端口映射
docker port <container_id>

# 检查容器是否在运行
docker ps

# 检查防火墙设置
sudo ufw status  # Ubuntu
```

### 3. 网络连接问题
```bash
# 检查网络配置
docker network ls
docker network inspect <network_name>

# 测试容器间连接
docker exec <container1> ping <container2>
```

### 4. 磁盘空间不足
```bash
# 清理未使用的资源
docker system prune

# 清理所有未使用的资源（谨慎使用）
docker system prune -a

# 检查磁盘使用情况
docker system df
```

### 5. 构建镜像失败
- 检查 Dockerfile 语法
- 确认 .dockerignore 文件是否正确
- 检查网络连接（如果需要下载依赖）
- 查看构建日志中的具体错误信息

## Docker 监控与日志

### 日志管理
```bash
# 查看实时日志
docker logs -f <container_id>

# 查看最近的日志
docker logs --tail 100 <container_id>

# 限制日志大小
docker run --log-opt max-size=10m --log-opt max-file=3 <image_name>
```

### 资源监控
```bash
# 查看容器资源使用情况
docker stats

# 查看特定容器
docker stats <container_id>

# 查看详细资源信息
docker inspect <container_id> | grep -i memory
```

## Docker 安全扫描

### 1. 使用 Docker Scout
```bash
# 扫描镜像漏洞
docker scout cves <image_name>

# 获取安全报告
docker scout quickview <image_name>
```

### 2. 使用 Trivy（第三方）
```bash
# 扫描镜像
trivy image <image_name>

# 扫描容器
trivy container <container_id>
```

## Docker 生态工具

### 1. Docker Compose
用于定义和运行多容器 Docker 应用程序。

### 2. Docker Swarm
原生 Docker 集群工具。

### 3. Docker Desktop
Docker 的桌面应用程序，包含 GUI 和开发工具。

### 4. Docker Hub
官方镜像仓库。

### 5. Docker Registry
私有镜像仓库。

### 6. Docker Content Trust
镜像签名和验证。

### 7. Docker Secrets
安全存储敏感数据。

### 8. Docker Configs
存储非敏感配置数据。

这个参考指南涵盖了 Docker 使用的主要方面，可作为日常使用的快速参考。