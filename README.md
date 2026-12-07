# md-link-check

只用 Python 标准库扫描 Markdown 文件里的 HTTP(S) 链接，报告失效链接。

## 用法

```bash
python md_link_check.py README.md
```

## 参数

| 参数 | 说明 | 默认值 |
| --- | --- | --- |
| `--timeout` | 单个请求的超时秒数 | `8.0` |

退出码：全部链接正常返回 `0`，发现失效链接返回 `1`。

## 测试

```bash
python -m unittest discover -s tests -v
```
