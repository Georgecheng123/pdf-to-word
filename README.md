# PDF 转 Word 在线转换器

一个基于 Web 的 PDF 转 Word 文档转换工具，支持大文件（200+页）转换。

## 技术栈

- **后端**: FastAPI (Python) + pdf2docx
- **前端**: React + Vite
- **部署**: Docker Compose + Nginx

## 功能特性

- 支持大文件 PDF 转换（200+ 页）
- 实时转换进度显示
- 转换完成后自动下载
- 文件名保留并添加时间戳

## 快速开始

### 使用 Docker Compose 启动

```bash
# 克隆仓库
git clone https://github.com/Georgecheng123/pdf-to-word.git
cd pdf-to-word

# 启动服务
docker compose up -d

# 访问服务
# 前端: http://localhost:8081
# 后端 API: http://localhost:8081/api
```

### 本地开发

**后端:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

**前端:**
```bash
cd frontend
npm install
npm run dev
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/upload` | POST | 上传 PDF 文件 |
| `/api/status/{task_id}` | GET | 查询转换状态 |
| `/api/download/{task_id}` | GET | 下载转换后的 Word 文件 |
| `/health` | GET | 健康检查 |

## 项目结构

```
pdf-to-word/
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py           # FastAPI 入口
│   └── converter.py      # PDF 转 Word 核心逻辑
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   └── src/
│       └── App.jsx       # 前端主组件
└── docker-compose.yml
```

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `PYTHONUNBUFFERED` | Python 日志实时输出 | 1 |

## 端口说明

- `8081`: 前端页面（nginx）
- `8000`: 后端 API（内部）

## License

MIT