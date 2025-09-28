# Docker 快速入门指南

## 准备工作

### 1. 安装 Docker
- **Windows/Mac**: 下载并安装 [Docker Desktop](https://www.docker.com/products/docker-desktop)
- **Linux**: 使用包管理器安装 Docker Engine

### 2. 验证安装
```bash
docker --version
docker run hello-world
```

## Docker 核心概念

### 1. 镜像 (Image)
- 应用程序的模板
- 只读的文件系统
- 可以用来创建容器

### 2. 容器 (Container)
- 镜像的运行实例
- 包含应用程序和其依赖
- 可以启动、停止、删除

### 3. Dockerfile
- 构建镜像的指令文件
- 包含创建镜像的步骤

### 4. 仓库 (Registry)
- 存储镜像的地方
- Docker Hub 是官方公共仓库

## 快速上手示例

### 1. 运行一个简单的容器
```bash
# 运行 Nginx 容器并映射端口
docker run -d -p 8080:80 --name my-nginx nginx:latest

# 访问 http://localhost:8080
# 停止容器
docker stop my-nginx

# 删除容器
docker rm my-nginx
```

### 2. 构建并运行自定义镜像

创建 `app.js`:
```javascript
const express = require('express');
const app = express();

app.get('/', (req, res) => {
  res.json({ message: 'Hello Docker!' });
});

app.listen(3000, () => {
  console.log('Server running on port 3000');
});
```

创建 `Dockerfile`:
```dockerfile
FROM node:14-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
EXPOSE 3000
CMD ["node", "app.js"]
```

创建 `package.json`:
```json
{
  "name": "myapp",
  "version": "1.0.0",
  "main": "app.js",
  "dependencies": {
    "express": "^4.17.1"
  },
  "scripts": {
    "start": "node app.js"
  }
}
```

构建和运行：
```bash
# 构建镜像
docker build -t myapp .

# 运行容器
docker run -p 3000:3000 myapp

# 在后台运行
docker run -d -p 3000:3000 --name mycontainer myapp
```

### 3. 使用 Docker Compose

创建 `docker-compose.yml`:
```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "3000:3000"
    volumes:
      - .:/app
    environment:
      - NODE_ENV=development
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
```

启动服务：
```bash
# 启动所有服务
docker-compose up

# 后台启动
docker-compose up -d

# 停止服务
docker-compose down
```

## 常用命令速查

### 镜像管理
```bash
# 拉取镜像
docker pull image_name

# 查看本地镜像
docker images

# 构建镜像
docker build -t name:tag .

# 删除镜像
docker rmi image_id
```

### 容器管理
```bash
# 查看运行中的容器
docker ps

# 查看所有容器
docker ps -a

# 启动/停止容器
docker start/stop container_id

# 删除容器
docker rm container_id

# 进入容器
docker exec -it container_id /bin/bash

# 查看日志
docker logs container_id
```

### 其他有用命令
```bash
# 查看系统信息
docker info

# 查看磁盘使用情况
docker system df

# 清理未使用资源
docker system prune
```

## Dockerfile 指令速览

- `FROM` - 指定基础镜像
- `RUN` - 执行命令
- `COPY` - 复制文件
- `CMD` - 启动命令
- `EXPOSE` - 暴露端口
- `ENV` - 设置环境变量
- `WORKDIR` - 设置工作目录

## Docker Compose 服务定义速览

```yaml
version: '3.8'
services:
  service_name:
    image: image_name
    build: .
    ports:
      - "host_port:container_port"
    volumes:
      - host_path:container_path
    environment:
      - ENV_VAR=value
    depends_on:
      - another_service
```

## 最佳实践

### 1. 构建优化
- 使用 `.dockerignore` 文件
- 合理安排 Dockerfile 指令顺序
- 使用多阶段构建
- 选择轻量级基础镜像

### 2. 安全考虑
- 使用非 root 用户
- 定期更新基础镜像
- 限制容器资源
- 扫描镜像漏洞

### 3. 管理策略
- 使用标签管理镜像版本
- 合理使用数据卷
- 配置健康检查
- 设置适当的重启策略

## 学习资源

本 Docker 学习包包含以下内容：

1. `docker_course.md` - 完整的 Docker 课程内容
2. `docker_practice.md` - 实践练习
3. `docker_reference.md` - 命令参考与最佳实践
4. `docker_labs.md` - 实验室场景与解决方案

## 下一步

1. 完成实践练习
2. 尝试部署自己的应用
3. 学习 Docker Swarm 或 Kubernetes
4. 探索 CI/CD 与 Docker 集成

开始你的 Docker 之旅吧！