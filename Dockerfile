# 1. 指定基础环境：使用官方的 Python 3.10 轻量级镜像
FROM python:3.10-slim

# 2. 设置工作目录：进入集装箱里的 /app 目录
WORKDIR /app

# 3. 复制依赖清单并安装
COPY requirements.txt .
# 使用阿里云镜像源加速下载（如果是海外服务器可删掉 -i 及其后面的部分）
RUN pip install --no-cache-dir -r requirements.txt

# 4. 把当前目录的所有代码复制到集装箱的 /app 里
COPY . .

# 5. 暴露容器的 8000 端口
EXPOSE 8000

# 6. 容器启动时执行的命令 (启动 FastAPI 服务)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
