# Git 原理与操作教程


### 为什么使用 Git？
- **版本控制**：跟踪文件的每一次修改
- **协作开发**：多人同时开发同一个项目
- **备份与恢复**：完整的历史记录，可随时恢复到任意版本
- **分支管理**：轻松创建、合并和管理分支

## 2. Git 核心原理

### Git 的三个区域
Git 将项目分为三个区域：

1. **Working Directory（工作目录）**：你在本地看到的文件系统
2. **Staging Area（暂存区/索引区）**：临时存储修改的地方
3. **Repository（仓库）**：存储所有版本历史的地方

### Git 三种状态
- **Modified（已修改）**：工作目录中的文件已被修改，但未提交到暂存区
- **Staged（已暂存）**：文件已添加到暂存区，等待提交
- **Committed（已提交）**：文件已提交到仓库

### Git 对象模型
Git 将数据存储为以下四种对象：
- **Blob**：存储文件内容
- **Tree**：存储目录结构
- **Commit**：存储提交信息
- **Tag**：为特定提交添加标签

## 3. Git 基本操作

### 初始化仓库
```bash
# 创建新仓库
git init

# 克隆远程仓库
git clone <repository-url>
```

### 配置 Git
```bash
# 全局配置（对所有仓库有效）
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# 仓库级别配置（仅对当前仓库有效）
git config user.name "Your Name"
git config user.email "your.email@example.com"

# 查看配置
git config --list
```

### 查看状态和差异
```bash
# 查看仓库状态
git status

# 查看文件修改差异
git diff                    # 查看未暂存的修改
git diff --staged          # 查看已暂存的修改
git diff HEAD              # 查看工作区与最新提交的差异
```

### 添加和提交
```bash
# 添加文件到暂存区
git add <file>             # 添加特定文件
git add .                  # 添加所有修改的文件
git add *.txt              # 添加特定类型文件

# 提交修改到仓库
git commit -m "Commit message"
git commit -a -m "Commit message"  # 自动添加所有修改文件并提交
```

### 查看提交历史
```bash
# 查看提交历史
git log
git log --oneline         # 简洁格式
git log --graph           # 显示分支合并图
git log --author="Name"   # 按作者过滤
git log --since="2 weeks ago"  # 按时间过滤
```

## 4. 分支操作

### 分支基本操作
```bash
# 查看所有分支
git branch
git branch -a             # 查看所有分支（包括远程分支）

# 创建分支
git branch <branch-name>  # 创建分支（不切换）
git checkout -b <branch-name>  # 创建并切换到分支
git switch -c <branch-name>    # Git 2.23+ 推荐使用

# 切换分支
git checkout <branch-name>
git switch <branch-name>

# 删除分支
git branch -d <branch-name>     # 删除已合并的分支
git branch -D <branch-name>     # 强制删除分支
```

### 分支合并
```bash
# 合并分支
git checkout main          # 切换到目标分支
git merge <branch-name>    # 将指定分支合并到当前分支

# 三方合并 vs 快进合并
# 快进合并：当目标分支没有新提交时
# 三方合并：当两个分支都有新提交时
```

### Rebase 操作
```bash
# 变基操作
git checkout <branch-name>
git rebase main            # 将当前分支变基到 main 分支

# 交互式变基
git rebase -i HEAD~3       # 交互式修改最近3次提交
```

## 5. 远程仓库操作

### 远程仓库管理
```bash
# 查看远程仓库
git remote -v

# 添加远程仓库
git remote add origin <repository-url>

# 更改远程仓库地址
git remote set-url origin <new-url>

# 删除远程仓库
git remote remove <remote-name>
```

### 推送和拉取
```bash
# 推送到远程仓库
git push origin <branch-name>
git push origin --all       # 推送所有分支
git push origin --tags      # 推送所有标签

# 从远程仓库拉取
git pull origin <branch-name>  # 等同于 git fetch + git merge
git fetch origin <branch-name> # 仅获取，不合并
```

### 远程分支操作
```bash
# 推送新分支到远程
git push -u origin <branch-name>

# 删除远程分支
git push origin --delete <branch-name>

# 跟踪远程分支
git branch --set-upstream-to=origin/<branch-name> <local-branch-name>
```

## 6. 撤销操作

### 撤销工作区修改
```bash
# 撤销指定文件的修改
git checkout -- <file>

# 撤销所有修改
git checkout -- .
```

### 撤销暂存区修改
```bash
# 将文件从暂存区移回工作区
git reset HEAD <file>

# 或者使用新命令
git reset <file>
```

### 撤销提交
```bash
# 修改最近一次提交（修改提交信息或内容）
git commit --amend -m "New commit message"

# 重置到指定提交
git reset --soft HEAD~1      # 保留工作区和暂存区更改
git reset --mixed HEAD~1     # 保留工作区更改，重置暂存区（默认）
git reset --hard HEAD~1      # 完全重置，丢失所有更改
```

### 丢弃未跟踪文件
```bash
# 查看将要删除的文件
git clean -n

# 删除未跟踪的文件
git clean -f

# 删除未跟踪的文件和目录
git clean -fd
```

## 7. 标签操作

### 创建标签
```bash
# 创建轻量标签
git tag <tag-name>

# 创建附注标签
git tag -a <tag-name> -m "Tag message"

# 为指定提交创建标签
git tag -a <tag-name> <commit-hash> -m "Tag message"
```

### 管理标签
```bash
# 查看所有标签
git tag

# 查看特定标签
git show <tag-name>

# 删除标签
git tag -d <tag-name>

# 推送标签到远程
git push origin <tag-name>
git push origin --tags        # 推送所有标签
```

## 8. 高级操作

### 储藏（Stash）
```bash
# 储藏当前修改
git stash

# 查看储藏列表
git stash list


# 弹出储藏
git stash pop                # 应用并删除最近的储藏
```

### 交互式添加
```bash
# 交互式选择修改的行
git add -p
```

### 重置操作详解
```bash
# Soft reset - 保留所有更改
git reset --soft HEAD~1

# Mixed reset - 保留工作区更改
git reset --mixed HEAD~1

# Hard reset - 丢弃所有更改
git reset --hard HEAD~1

# 选择性重置
git reset HEAD <file>        # 从暂存区移除文件
```

## 9. 工作流与最佳实践

### Git Flow 工作流
```bash
# 主要分支
main/master    # 生产环境代码
develop        # 开发环境代码

# 辅助分支
feature/*      # 功能开发分支
release/*      # 发布准备分支
hotfix/*       # 紧急修复分支
```

### 常用工作流示例
```bash
# 开始新功能开发
git checkout develop
git pull origin develop
git checkout -b feature/new-feature

# 开发完成后
git add .
git commit -m "Add new feature"
git push origin feature/new-feature

# 合并到主分支
git checkout develop
git merge feature/new-feature
git branch -d feature/new-feature
```

### 提交信息规范
```
feat: 新功能
fix: 修复 bug
docs: 文档更新
style: 代码格式调整
refactor: 重构代码
test: 测试相关
chore: 构建过程或辅助工具变动
```

## 10. Git 配置和别名

### 配置选项
```bash
# 颜色配置
git config --global color.ui auto

# 自动修正大小写错误
git config --global help.autocorrect 1

# 设置默认编辑器
git config --global core.editor "vim"

# 设置换行符处理
git config --global core.autocrlf true    # Windows
git config --global core.autocrlf input   # Mac/Linux
```

### Git 别名
```bash
# 创建别名
git config --global alias.st status
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.ci commit
git config --global alias.unstage 'reset HEAD --'
git config --global alias.last 'log -1 HEAD'
git config --global alias.visual '!gitk'

# 使用别名
git st    # 等同于 git status
git co    # 等同于 git checkout
```

## 11. 故障排除与恢复

### 常见问题及解决方案

1. **文件冲突**：手动编辑冲突部分，然后添加并提交
```bash
# 查看冲突文件
git status

# 编辑冲突文件，解决冲突后
git add <conflicted-file>
git commit
```

2. **误删除文件恢复**
```bash
# 恢复已删除但未提交的文件
git checkout HEAD -- <file>

# 恢复已提交删除的文件
git checkout <commit-hash> -- <file>
```

3. **找回丢失的提交**
```bash
# 查看引用日志
git reflog

# 恢复到指定状态
git reset --hard HEAD@{n}
```

## 12. Git 工具和 GUI

### 命令行工具
- **Git Bash**：Windows 下的 Git 命令行工具
- **Terminal**：Mac/Linux 下的终端
