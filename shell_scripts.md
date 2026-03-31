# 1. **git命令**
## 首次推送代码到 Git 仓库
### 创建本地仓库
首先在本地创建项目文件夹并初始化 Git 仓库：
```shell
# 创建项目文件夹并进入
mkdir my-project
cd my-project

# 初始化Git仓库
git init

# 添加文件到暂存区（.表示添加所有文件）
git add .

# 提交到本地仓库
git commit -m "Initial commit"
```
### 在远程服务器创建仓库
在 GitHub、GitLab 或其他代码托管平台上创建一个新的空仓库，记录下仓库的 URL。
### 关联本地和远程仓库
```shell
# 添加远程仓库地址（origin是默认别名）
git remote add origin <远程仓库URL>

# 查看已配置的远程仓库
git remote -v
```
### 首次推送代码
```shell
# 推送主分支代码到远程仓库
# -u参数将本地分支与远程分支关联，以后可以直接使用git push
git push -u origin main  # 或者master，取决于你的主分支名称

# 如果遇到分支名称不匹配的问题，可以使用以下命令
git push -u origin main:master  # 将本地main分支推送到远程master分支
```
## 更新代码并推送到 Git 仓库
完成代码修改后，需要将更新推送到远程仓库。
### 查看文件状态
```shell
# 查看文件修改状态
git status
```
### 添加修改到暂存区
```shell
# 添加所有修改到暂存区
git add .

# 或者只添加特定文件
git add file1.txt file2.py
```
### 提交修改到本地仓库
```shell
# 提交修改并添加描述信息
git commit -m "Update: 添加了新功能"

# 如果只想快速提交，可以使用-a参数跳过add步骤（但只能提交已跟踪的文件）
git commit -am "Update: 修复了bug"
```
### 拉取最新代码（可选但推荐）
在推送前先拉取最新代码，避免冲突：
```shell
# 拉取远程分支最新代码并与本地分支合并
git pull origin main
```
### 推送更新到远程仓库
```shell
# 推送本地分支到远程仓库
git push origin main

# 如果已关联远程分支，可以简化为
git push
```
## 其他常用命令
### 创建并切换分支
```shell
# 创建新分支
git branch feature/new-feature

# 切换到新分支
git checkout feature/new-feature

# 或者一步到位创建并切换分支
git checkout -b feature/new-feature
```
### 推送新分支到远程仓库
```shell
# 推送本地新分支到远程仓库
git push -u origin feature/new-feature
```
### 解决冲突
当多人协作或推送前未拉取最新代码时，可能会遇到冲突：
```shell
# 拉取时发现冲突
git pull origin main

# 查看冲突文件
git status

# 手动解决冲突后
git add .
git commit -m "Merge: 解决冲突"
git push origin main
```
# 2. **conf命令**
```shell
# 查看config配置
pip config list
```
```shell
# 关于配置文件的作用域说明：
# global：影响所有用户和环境（全局配置）
# user：影响当前用户的所有环境（用户配置）
# site：仅影响当前虚拟环境中的 pip 配置
# 设置pip代理
pip config --site set global.proxy http://127.0.0.1:7890
```
```shell
# 删除pip代理
pip config --site unset global.proxy
```
```shell
# 设置pip安装路径为清华源
pip config --site set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```
# 3. **Python 环境管理**
```shell
# 将当前环境中的依赖库更新到requirements.txt
pip freeze > requirements.txt
```
```shell
# 将当前项目中使用到的依赖库更新到requirements.txt
pipreqs .
```
```shell
# 创建虚拟环境
python -m venv venv
```
```shell
# 激活虚拟环境
venv\Scripts\activate
```
```shell
# 退出虚拟环境
deactivate
```
