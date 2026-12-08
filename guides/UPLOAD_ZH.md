# 上传 GitHub 与展示页面

本包是 Endo-STA 作品集适配，不是完整论文模型复现。建议新建
`endo-sta-portfolio`，不要覆盖已有同名研究仓库或 BOSR 仓库。
提交前请所有相关代码/素材权利人确认公开范围。
本次真实结果版包含少量研究图片：请先确认来源数据的图片公开权限；这些图片
不属于代码的 MIT 许可。不要将“已有访问权限”等同于“可以公开分发”。

## 推荐方法：GitHub Desktop

1. 将上传 ZIP 的全部内容解压到一个新工作目录。打开后应直接看到 README.md、
   pyproject.toml、src、docs、tests，而不是只有一个 ZIP。
2. GitHub Desktop 登录你自己的账号，File → Add local repository。
   选择该目录；如果提示尚不是 Git 仓库，使用 Create a Repository 创建本地仓库，
   注意 Local path 与仓库名称组合后应指向当前目录，不要额外套一层。
   也可用下一节命令初始化后再 Add local repository。
3. 检查 Changes：不得出现临床数据、权重、论文 PDF 或内部文件。运行测试。
4. 由首位维护者审核本初稿后，填写真实的首次提交说明，再 Commit。
5. Publish repository：先设为 Private，与朋友完成实际修改和审核后再决定公开。
   本包本身没有创建远程仓库、替你提交代码或生成任何伪造历史。

## 命令行首次上传

先在 GitHub 右上角 + → New repository，新建空仓库，不勾选自动添加 README。
在本地 `repository` 目录打开终端，按自己的实际信息填写：

```sh
git init -b main
git config user.name "YOUR_NAME"
git config user.email "YOUR_VERIFIED_OR_NOREPLY_EMAIL"
git add .
git diff --cached --stat
git diff --cached
git commit -m "Prepare Endo-STA portfolio and public reference utilities"
git remote add origin https://github.com/YOUR_USERNAME/endo-sta-portfolio.git
git push -u origin main
```

不要在命令中放密码或访问令牌。使用 GitHub Desktop 或 Git Credential Manager
提供的正常登录流程。不要将本包 ZIP 当成唯一文件直接上传。

## 邀请朋友

GitHub 仓库 → Settings → Collaborators / Manage access → Add people，
输入朋友的 GitHub 用户名并邀请。朋友接受后，用自己的账号 Clone 仓库。
不要共用账号、替对方设置提交身份，或为了比例制造无实质改动的提交。

双方采用短分支 + Pull Request：

```sh
git pull --ff-only
git switch -c feature/page-interactions
# 实际修改、测试后，再添加本次涉及的具体文件。
git add docs/index.html docs/styles.css docs/app.js
git diff --cached
git commit -m "Refine interactive project presentation"
git push -u origin feature/page-interactions
```

到 GitHub 创建 Pull Request，请另一位审核后合并。下一轮工作前双方重新
`git pull --ff-only`。分支名和提交说明应描述本次真实工作，不机械照抄示例。
页面 70/30 的任务分配见单独的协作交接文件；这是计划，不是历史贡献证明。

## 发布 GitHub Pages

静态页面都在 `docs/`，没有 npm 构建步骤。

1. 确认仓库的公开范围及当前 GitHub 套餐支持 Pages。GitHub Free 通常用公开仓库。
   注意：可发布的 Pages 页面默认可能对外公开，不能当作临床数据的私密托管。
2. 仓库 Settings → Pages → Build and deployment。
3. Source 选择 **Deploy from a branch**。
4. Branch 选择 **main**，Folder 选择 **/docs**，点击 Save。
5. 等待 Pages 构建结束，打开 Settings → Pages 给出的实际网址。
   项目页通常为 `https://YOUR_USERNAME.github.io/endo-sta-portfolio/`。
6. 检查图片、导航、比较滑块、AAME 滑块和手机布局。`.nojekyll` 应保留。
7. 更新页面时提交修改到 docs/ 并合并 main，Pages 随之更新。

`checks.yml` 只执行测试和公开包检查，不负责发布 Pages。
页面在正常的 github.io 项目路径下会自动推导仓库链接；在本地预览时按钮
指向本页 quick start，不展示尚不存在的仓库地址。

官方文档：
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository

## 上传后核对

- 仓库根目录能看到 README 与代码，网站打开的是作品集而不是源码目录。
- 两位成员的提交来自各自身份，且 PR 对应真实修改。
- 页面使用存档研究结果，公开 CLI 另有 history-copy 教学示例；不要混称为同一次运行。
- 六组案例的输入、输出、参考图保持同一编号；运行图片校验脚本。
- 不把“投过某期刊”写成“已被某期刊接收”。
- 实际完成的任务再列入作品集/简历，页面维护比例不等同于科研作者贡献。
