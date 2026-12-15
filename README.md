# 定位助手（开发验证版）

中文 iPhone / iPad 工具，集成 SideStore 自身续签和 StikDebug 位置模拟，需要独立 LocalDevVPN、开发者模式及每台设备自己的配对文件。

当前修复版 **0.2.6（10）** 将 SideStore 自身签名/续签引擎更新到适配 iPadOS 27 系列的上游开发提交，并把旧的 AppManager 整文件覆盖改为兼容桥接；错误提示会显示安全的系统错误域，便于定位系统 API 不兼容。保留随安装包提供的开发者映像、私钥保存修复和独立续签回执；不会自动撤销已有证书。同一签名账号的设备需复用同一份含私钥证书，每台设备仍需自己的配对文件。具体改动和验证边界见 [0.2.6 兼容性修复](overlay/docs/0.2.6-iPadOS-27-兼容性修复.md)。

用户的 iPadOS 27.2.1 安装 0.2.5 后，账号验证与定位模拟成功，但自身续签失败并只报告“底层服务失败（代码 3）”。本修复按系统兼容性处理：更新 SideStore、SideSign、minimuxer 与 Xcode 27 构建工具链，并把底层错误域纳入脱敏诊断。源码和 CI 通过仍不能替代 iPadOS 27.2.1 真机续签验证；本修复不要求用户抹除设备、撤销证书或删除原 App。详细状态见 [验收记录](overlay/docs/验收记录.md)。

Apple 登录错误 -80045、-22421、-90010 仍可能发生，代码修复与编译成功不保证 Apple 当前允许登录。安装、定位、恢复与自身续签分别验证。

## 获取安装包

在 Actions → Build Chinese Location Assistant 中选择成功运行，下载 LocationAssistant-unsigned-for-local-signing。解压的 IPA 需要通过 iloader 本地重新签名安装；更新时使用相同签名账号覆盖安装，保留原 App。原版 SideStore 导出完整 p12 的入口在证书列表长按菜单中，具体见 [安装与恢复指南](overlay/docs/安装与恢复指南.md)。

## 源码与构建

仓库保存修改覆盖文件，完整源码由 upstream-lock.json 指定的提交还原，保留上游许可证，不跟随上游分支自动更新。

```sh
python3 -B scripts/materialize.py
brew install ldid
bash project/scripts/assistant/build.sh
```

GitHub Actions 使用 macOS / Xcode，产物在 project/.build/artifacts/。Windows 不能直接执行 iOS 编译。

主界面为定位、续签、设置。选点后点击开始才提交位置，清除失败保留未知状态；收藏保存在设备上。在设置中准备本地开发者映像，再连接 LocalDevVPN 挂载；挂载时仍可能需要 Apple 个性化服务。只提供手动自身续签，不提供其他 IPA 安装、JIT 或路线模拟。最低安装版本暂设 17.4，系统兼容性以实测为准。

不要上传 Apple 账号、私钥、配对、UDID 或私人收藏。项目采用 AGPL-3.0，来源见 THIRD_PARTY_NOTICES.md；早期内部审查与版本说明保留作历史记录。
