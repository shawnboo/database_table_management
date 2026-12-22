# GitHub 上传与发布检查表

## 先决定是否允许上传

- 获得代码所有者/所属单位的授权；私有仓库也必须遵守内部代码/数据安全制度。
- 首次建议建立Private仓库。公开前完成安全和许可证审查。
- 本准备包不含原业务Excel/SQL/截图，不含真实密码；源代码内部连接和业务表默认示例已替换为通用示例。
- 其他真实配置、业务表头/截图、运行结果和历史提交需要你自行复核。
- 当前未选许可证，不应标为MIT/Apache或声称已完成开源授权。

## 方法一：网页上传

1. 解压仓库上传包，进入包含README和主脚本的那层目录。
2. 在GitHub创建新仓库，填写名称和可见性；新空仓库不要另行初始化冲突的README/.gitignore/License。
3. 使用页面“Add file / Upload files”（空仓库页面可能显示上传入口）上传根目录内容及子目录。
4. 核对`.github/`、`.gitignore`、`docs/`、`tests/`、`examples/`是否完整；隐藏目录未被选中时改用Git上传。
5. 查看预览后提交。不要只把整个ZIP当成仓库唯一文件；ZIP仅为交付/解压容器。
6. 查看README链接与Actions记录。工作流仅测试模拟逻辑，不连接真实数据库。

## 方法二：Git上传（新空仓库）

在解压的仓库根目录执行；先替换YOUR_ACCOUNT/YOUR_REPOSITORY，使用获批准的GitHub认证方式，不把token放进URL或脚本。

```bash
git init
git add .
git status --short
git diff --cached --stat
git diff --cached
# 人工确认无凭据、内网信息和真实业务附件后再提交
git commit -m "Prepare database table manager v12"
git branch -M main
git remote add origin https://github.com/YOUR_ACCOUNT/YOUR_REPOSITORY.git
git push -u origin main
```

已有仓库应先clone、创建分支、复制文件并按原协作流程提交，不能直接强制覆盖已有远程历史。默认分支不是main时，调整工作流分支配置。

## 发布前必查

- [ ] 源码和发布权限已获确认。
- [ ] 已运行本地单元测试并查看结果。
- [ ] Oracle/MySQL实际环境测试已有计划，未把单元测试当作生产验证。
- [ ] 内部地址、账号/密码、证书、真实Excel/SQL/截图/结果未被提交。
- [ ] README、文档、requirements、测试、工作流链接完整。
- [ ] LICENSE已由有权主体决定；未决定则不宣称开源许可证。
- [ ] 公开/私有范围和维护责任已明确。
- [ ] 如需Release，版本标签及描述经过审核；当前v12不是自动创建的GitHubRelease。

`.gitignore`只影响未跟踪文件，不会自动删除已经提交的文件或历史敏感内容。如误提交有效凭据，先作废/轮换，再按GitHub官方流程处理历史，不能只删当前文件。

## 官方参考

- [创建仓库](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository)
- [上传文件](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)
- [用命令行导入已有代码](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github)
- [忽略文件](https://docs.github.com/en/get-started/git-basics/ignoring-files)
- [仓库许可证](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)
- [移除敏感数据](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
