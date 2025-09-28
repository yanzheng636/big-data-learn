# Docker 实验室：常见场景与解决方案

## 实验1：构建优化的 Node.js 应用镜像

### 场景
你有一个 Node.js 应用，需要构建一个生产就绪的 Docker 镜像，要求镜像体积小、安全性高。

### 解决方案

#### 问题1：基础镜像过大
**不好的做法：**
```dockerfile
FROM node:14
WORKDIR /app
COPY . .
RUN npm install
EXPOSE 3000
CMD ["npm", "start"]
```

**改进做法：**
```dockerfile
# 使用 Alpine Linux 作为基础镜像，体积更小
FROM node:14-alpine

# 创建应用用户以提升安全性
RUN addgroup -g 1001 -S nodejs &&\
    adduser -S nextjs -u 1001

WORKDIR /app

# 先复制 package 文件，利用 Docker 缓存
COPY --chown=nextjs:nodejs package*.json ./

# 安装生产依赖，清理缓存
RUN npm ci --only=production && npm cache clean --force

# 复制应用代码
COPY --chown=nextjs:nodejs . .

# 切换到非 root 用户
USER nextjs

EXPOSE 3000

CMD ["npm", "start"]
```

#### 问题2：多阶段构建进一步优化
```dockerfile
# 构建阶段
FROM node:14-alpine AS deps
RUN apk add --no-cache libc6-compat
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

# 构建阶段（如果需要构建步骤）
FROM node:14-alpine AS builder
RUN apk add --no-cache libc6-compat
WORKDIR /app
COPY . .
COPY --from=deps /app/node_modules ./node_modules
RUN npm run build

# 运行阶段
FROM node:14-alpine AS runner
RUN apk add --no-cache libc6-compat
RUN addgroup -g 1001 -S nodejs &&\
    adduser -S nextjs -u 1001
WORKDIR /app
COPY --from=builder --chown=nextjs:nodejs /app/node_modules ./node_modules
COPY --from=builder --chown=nextjs:nodejs /app/dist ./dist
COPY --from=builder --chown=nextjs:nodejs /app/package*.json ./
USER nextjs
EXPOSE 3000
CMD ["npm", "start"]
```

## 实验2：部署带有数据库的 Web 应用

### 场景
你需要部署一个 Web 应用，该应用需要连接到数据库，并且需要数据持久化。

### 解决方案

#### docker-compose.yml
```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "3000:3000"
    environment:
      - DATABASE_URL=postgresql://app_user:password@db:5432/myapp_db
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
    volumes:
      - ./uploads:/app/uploads  # 持久化上传文件
    restart: unless-stopped

  db:
    image: postgres:13-alpine
    environment:
      POSTGRES_DB: myapp_db
      POSTGRES_USER: app_user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"  # 仅在开发环境暴露
    restart: unless-stopped

  redis:
    image: redis:6-alpine
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
```

#### 初始化脚本 `init.sql`
```sql
-- 数据库初始化脚本
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 插入初始数据
INSERT INTO users (username, email) VALUES 
    ('admin', 'admin@example.com'),
    ('user1', 'user1@example.com')
ON CONFLICT DO NOTHING;
```

## 实验3：Docker 网络配置与容器通信

### 场景
你有多个微服务需要相互通信，需要配置合适的网络。

### 解决方案

#### 使用自定义网络
```yaml
version: '3.8'

services:
  frontend:
    image: nginx:alpine
    ports:
      - "80:80"
    networks:
      - frontend
    depends_on:
      - backend

  backend:
    build: ./backend
    networks:
      - frontend
      - backend
    depends_on:
      - database

  database:
    image: postgres:13
    environment:
      POSTGRES_DB: myapp
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - db_data:/var/lib/postgresql/data
    networks:
      - backend

  monitoring:
    image: prom/prometheus
    ports:
      - "9090:9090"
    networks:
      - monitoring
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

networks:
  frontend:
    driver: bridge
  backend:
    driver: bridge
  monitoring:
    driver: bridge

volumes:
  db_data:
```

#### 网络安全考虑
```yaml
version: '3.8'

services:
  frontend:
    image: nginx:alpine
    ports:
      - "80:80"
    networks:
      - public
    security_opt:
      - no-new-privileges:true

  backend:
    build: .
    networks:
      - public
      - private
    security_opt:
      - no-new-privileges:true

  database:
    image: postgres:13
    networks:
      - private
    security_opt:
      - no-new-privileges:true

networks:
  public:
    driver: bridge
    internal: false  # 可以访问外网
  private:
    driver: bridge
    internal: true   # 不可访问外网，仅服务间通信
```

## 实验4：数据持久化和备份策略

### 场景
你需要确保应用数据不会因为容器重建而丢失，并能够进行数据备份。

### 解决方案

#### 使用命名卷
```yaml
version: '3.8'

services:
  app:
    image: myapp:latest
    volumes:
      - app_data:/app/data
      - logs:/app/logs
    restart: unless-stopped

  backup:
    image: alpine:latest
    volumes:
      - app_data:/data:ro
      - backup_storage:/backup
    command: |
      sh -c "
        apk add --no-cache tar gzip &&
        tar -czf /backup/backup-$(date +%Y%m%d-%H%M%S).tar.gz -C /data . &&
        find /backup -name 'backup-*.tar.gz' -mtime +7 -delete
      "

volumes:
  app_data:
  logs:
  backup_storage:
```

#### 使用绑定挂载（开发环境）
```yaml
version: '3.8'

services:
  app:
    build: .
    volumes:
      # 开发时绑定源代码目录
      - .:/app
      - /app/node_modules  # 避免覆盖容器中的 node_modules
      # 持久化数据库文件
      - ./data:/app/data
      # 日志文件持久化
      - ./logs:/app/logs
    environment:
      - NODE_ENV=development
    command: npm run dev
```

## 实验5：环境配置管理

### 场景
你需要在不同环境下（开发、测试、生产）使用不同的配置。

### 解决方案

#### 使用环境变量文件
创建 `.env` 文件：
```
# 通用环境变量
NODE_ENV=production
PORT=3000

# 数据库配置
DB_HOST=db
DB_PORT=5432
DB_NAME=myapp
DB_USER=user

# Redis 配置
REDIS_HOST=redis
REDIS_PORT=6379

# API 密钥
API_KEY=your-api-key
```

#### Docker Compose 环境配置
```yaml
version: '3.8'

# 开发环境
services:
  app:
    build: .
    env_file:
      - .env
      - .env.development
    ports:
      - "3000:3000"
    volumes:
      - .:/app
      - /app/node_modules
    environment:
      - NODE_ENV=development
    command: npm run dev

# 生产环境
# docker-compose.prod.yml
services:
  app:
    image: myapp:latest
    env_file:
      - .env
      - .env.production
    ports:
      - "80:3000"
    environment:
      - NODE_ENV=production
    restart: unless-stopped
```

#### 使用 Docker Secrets（生产环境推荐）
```yaml
version: '3.8'

services:
  app:
    build: .
    environment:
      - DATABASE_URL=postgresql://user:$(cat /run/secrets/db_password)@db:5432/myapp
    secrets:
      - db_password
    configs:
      - nginx_conf
    restart: unless-stopped

secrets:
  db_password:
    file: ./secrets/db_password.txt

configs:
  nginx_conf:
    file: ./config/nginx.conf
```

## 实验6：健康检查和自动恢复

### 场景
你需要监控应用健康状态，并在应用不健康时自动重启。

### 解决方案

#### 容器健康检查
```dockerfile
FROM node:14-alpine

WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .

# 添加健康检查端点
EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:3000/health || exit 1

CMD ["npm", "start"]
```

#### Docker Compose 健康检查
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "3000:3000"
    healthcheck:
      test: ["CMD", "wget", "--quiet", "--tries=1", "--spider", "http://localhost:3000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    restart: on-failure:3
    deploy:
      restart_policy:
        condition: on-failure
        delay: 5s
        max_attempts: 3
        window: 120s
        
  db:
    image: postgres:13
    environment:
      POSTGRES_DB: myapp
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U user -d myapp"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: on-failure
```

## 实验7：资源限制和性能优化

### 场景
你需要限制容器资源使用，防止容器消耗过多系统资源。

### 解决方案

#### 资源限制配置
```yaml
version: '3.8'

services:
  app:
    build: .
    deploy:
      resources:
        limits:
          cpus: '0.5'
          memory: 512M
        reservations:
          cpus: '0.25'
          memory: 256M
    ulimits:
      nofile:
        soft: 65536
        hard: 65536
    restart: unless-stopped
```

#### 使用命令行限制资源
```bash
# 限制 CPU 和内存
docker run -m 512m --cpus="0.5" --name myapp myapp:latest

# 限制文件描述符数量
docker run --ulimit nofile=1024:1024 myapp:latest

# 限制磁盘使用
docker run --storage-opt size=12G myapp:latest
```

## 实验8：安全加固

### 场景
你需要确保 Docker 部署是安全的，防止常见的安全风险。

### 解决方案

#### 安全 Dockerfile
```dockerfile
# 使用官方、可信的基础镜像
FROM node:14-alpine

# 创建非 root 用户
RUN addgroup -g 1001 -S appgroup && \
    adduser -S appuser -u 1001 -G appgroup

# 设置工作目录
WORKDIR /app

# 设置安全权限
RUN chown appuser:appgroup /app
COPY --chown=appuser:appgroup package*.json ./
RUN npm ci --only=production
COPY --chown=appuser:appgroup . .

# 切换到非 root 用户
USER appuser

# 暴露端口
EXPOSE 3000

CMD ["npm", "start"]
```

#### 安全运行配置
```bash
# 运行时安全选项
docker run \
  --user 1001:1001 \
  --read-only \
  --tmpfs /tmp \
  --cap-drop ALL \
  --security-opt no-new-privileges:true \
  myapp:latest
```

#### Docker Compose 安全配置
```yaml
version: '3.8'

services:
  app:
    build: .
    security_opt:
      - no-new-privileges:true
    read_only: true
    tmpfs:
      - /tmp
      - /run
    cap_drop:
      - ALL
    user: "1001:1001"
    environment:
      - NODE_ENV=production
    restart: unless-stopped
```

## 实验总结

通过这些实验，你应该掌握了：

1. 如何构建优化的 Docker 镜像
2. 如何配置多容器应用
3. 如何设置合适的网络
4. 如何实现数据持久化
5. 如何管理环境配置
6. 如何设置健康检查
7. 如何限制资源使用
8. 如何加固安全性

继续实践这些场景，将帮助你更好地使用 Docker 部署和管理应用。