#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1])
def replace_file(rel, pairs):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in s:
            print(f"WARNING: expected text not found in {rel}: {old}")
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")

replace_file("mdc0/Modules/HideHomeBarView.swift", [
    ("@State private var homeBarStatus: String = \"\"", "@State private var homeBarStatus: String = \"\"\n    @State private var showRespringConfirmation = false"),
    ('Button("Apply")', 'Button("应用")'),
    ('? "Success" : "Failed"', '? "成功" : "失败"'),
    ('title: "Hide Home Bar"', 'title: "隐藏白条"'),
    ('            Spacer()\n            ActionStatusCircle(status: homeBarStatus)', '''            Button {
                showRespringConfirmation = true
            } label: {
                Label("注销桌面", systemImage: "arrow.clockwise.circle")
            }
            .buttonStyle(.bordered)

            Spacer(minLength: 4)
            ActionStatusCircle(status: homeBarStatus)'''),
    ('''        .foregroundColor(.primary)
    }
}''', '''        .foregroundColor(.primary)
        .confirmationDialog("确认注销桌面？", isPresented: $showRespringConfirmation, titleVisibility: .visible) {
            Button("立即注销桌面", role: .destructive) {
                if let url = URL(string: "respring://") {
                    if UIApplication.shared.canOpenURL(url) {
                        UIApplication.shared.open(url, options: [:], completionHandler: nil)
                    } else {
                        fetchAndOpenRespringAssetFromGitHub()
                    }
                }
            }
            Button("取消", role: .cancel) { }
        } message: {
            Text("将重新加载桌面进程，不会重启整台设备。")
        }
    }
}''')
])

replace_file("mdc0/ContentView.swift", [
    ('ModuleCard(title: "Hide Dock"', 'ModuleCard(title: "隐藏 Dock"'),
    ('ModuleCard(title: "Transparent Noti & Media Player"', 'ModuleCard(title: "透明通知与媒体播放器"'),
    ('ModuleCard(title: "Hide Home Bar"', 'ModuleCard(title: "隐藏白条"'),
    ('ModuleCard(title: "Hide LS Flash & Camera"', 'ModuleCard(title: "隐藏锁屏手电筒与相机"'),
    ('ModuleCard(title: "Remove App Switcher Blur"', 'ModuleCard(title: "移除多任务切换模糊"'),
    ('ModuleCard(title: "Disable Camera Shutter Sound"', 'ModuleCard(title: "关闭相机快门声"'),
    ('ModuleCard(title: "Remove Passcode Theme"', 'ModuleCard(title: "移除密码界面主题"'),
    ('ModuleCard(title: "Liquid Detection Icon"', 'ModuleCard(title: "液体检测图标"'),
    ('ModuleCard(title: "Status Bar Override"', 'ModuleCard(title: "状态栏样式覆盖"'),
    ('ModuleCard(title: "Disable Call Record Notice Sound"', 'ModuleCard(title: "关闭通话录音提示音"'),
    ('ModuleCard(title: "Status Legend"', 'ModuleCard(title: "状态说明"'),
    ('ModuleCard(title: "Credits"', 'ModuleCard(title: "致谢"'),
    ('.navigationTitle("mdc0")', '.navigationTitle("隐藏白条")'),
    ('Label("Respring", systemImage:', 'Label("注销桌面", systemImage:'),
    ('Text("New Version Available")', 'Text("发现新版本")'),
    ('Text("Version \\(githubUpdater.latestVersion ?? \"\") is available. Do you want to download it?")', 'Text("发现版本 \\(githubUpdater.latestVersion ?? \"\")，是否下载更新？")'),
    ('Text("Download")', 'Text("下载")'),
    ('Text("Later")', 'Text("稍后")')
])

# App display name is supplied by the CI build setting, not by the upstream project.
print("Prepared Chinese localization and the independent in-card Respring confirmation.")
