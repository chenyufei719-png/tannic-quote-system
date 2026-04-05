# 坦尼克导摄报价系统（部署版）

## 简介

坦尼克导摄团队专业报价系统，支持：
- 多机位配置计算
- 直播/录播报价
- 外地运费自动计算
- 折扣管理

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 部署到 Streamlit Cloud

1. Fork 本仓库到 GitHub
2. 登录 [Streamlit Cloud](https://streamlit.io/cloud)
3. 创建 New App，选择 GitHub 仓库
4. 主文件选择 `app.py`
5. 点击 Deploy

## 价格配置

价格信息已加密存储在 `config.py` 中，如需修改请联系管理员。
