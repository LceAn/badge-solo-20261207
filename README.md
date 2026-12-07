# md-link-check

[![test](https://github.com/LceAn/md-link-check/actions/workflows/test.yml/badge.svg)](https://github.com/LceAn/md-link-check/actions/workflows/test.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

只用 Python 标准库扫描 Markdown 文件里的 HTTP(S) 链接，报告失效链接。零依赖，方便直接丢进 CI。

## 安装

```bash
pip install md-link-check
```

也可以直接用源码，不需要安装依赖：

```bash
python md_link_check.py README.md
python md_link_check.py --skip-local --workers 8 docs/*.md
cat README.md | python md_link_check.py -
```

## 参数

| 参数 | 说明 | 默认值 |
| --- | --- | --- |
| `--skip-local` | 跳过 localhost / 127.0.0.1 链接 | 关闭 |
| `--timeout` | 单个请求的超时秒数 | `8.0` |
| `--user-agent` | 请求使用的 User-Agent | `md-link-check/0.1` |
| `--workers` | 并发请求数 | `1` |

同一 URL 在多个文件出现时全局只查一次；`--workers` 大于 1 时用线程池并发请求。

部分站点拒绝 `HEAD` 请求（返回 405/501），工具会自动回退到 `GET` 再判断。

退出码：全部链接正常返回 `0`，发现失效链接返回 `1`。

## CI 示例

```yaml
- name: Check links
  run: python md_link_check.py --skip-local --workers 8 docs/*.md
```

## 测试

```bash
python -m unittest discover -s tests -v
```

## 开发

```bash
make test
```

见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

[MIT](LICENSE)
