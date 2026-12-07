# md-link-check

只用 Python 标准库扫描 Markdown 文件里的 HTTP(S) 链接，报告失效链接。

## 用法

```bash
python md_link_check.py README.md
```

## 测试

```bash
python -m unittest discover -s tests -v
```
