# 贡献指南

欢迎提 issue 和 PR。

## 开发环境

只需要 Python 3.10+，项目本身零依赖。

```bash
git clone https://github.com/LceAn/md-link-check.git
cd md-link-check
make test
```

## 提交 PR

- 一个 PR 只做一件事，改动大时先开 issue 讨论。
- 新增行为要带测试，测试不访问真实网络，用 `unittest.mock` 打桩。
- 提交前跑 `make test`。
- PR 描述里写清楚动机和验证方式，关联对应 issue。

## 测试约定

`tests/` 下所有测试都是离线单测，不要在测试里请求外部站点。
