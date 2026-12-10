# 上游 IOPaint

本仓库在首次提交之外，用 `git merge --allow-unrelated-histories` 导入了
[Sanster/IOPaint](https://github.com/Sanster/IOPaint) 的 `main` 分支及其历史。

| 项 | 值 |
| --- | --- |
| 上游地址 | https://github.com/Sanster/IOPaint.git |
| 导入时的提交 | `61a759fb3f332bacdce8b2813f4837495c9b86e0` |
| 上游版本标记 | 1.6.0（`main` 在该标记之后还有少量提交） |
| 许可证 | Apache-2.0，见仓库根目录 `LICENSE` |

远程名称不会随 git push 带走。以后同步时在本仓库执行：

```bash
git remote add upstream https://github.com/Sanster/IOPaint.git
git fetch upstream
git merge upstream/main
```

如果 `upstream` 远程已经存在，跳过第一条。合并后保留本仓库对品牌、界面、
桌面启动和打包的改动，不要用上游文件覆盖 `iopaint/brand.json`。
