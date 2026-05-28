# Baidu Image Crawler

一个简单的百度图片下载工具。输入关键词后，程序会从百度图片搜索结果中提取图片地址，并保存到本地目录。

## 功能

- 支持关键词搜索
- 支持设置下载数量
- 自动跳过无法访问或非图片响应
- 文件名自动清理，避免非法字符
- 下载间隔可配置，避免过快请求

## 安装

```powershell
cd D:\Pythondev3.13\PythonProject\baidu-image-crawler
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## 使用

下载 20 张“猫”的图片：

```powershell
python main.py 猫 --limit 20
```

指定保存目录：

```powershell
python main.py 风景 --limit 30 --output D:\images\baidu
```

调整请求间隔：

```powershell
python main.py 壁纸 --limit 50 --delay 0.8
```

## 注意

请合理控制下载频率，并遵守目标网站的使用条款和版权要求。下载到的图片是否可以使用，取决于图片本身的版权许可。
