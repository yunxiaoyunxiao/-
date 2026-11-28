#!/usr/bin/env python3
"""Prepare a minimal Chinese MDC0 build with only two actions."""
from pathlib import Path
import sys

root = Path(sys.argv[1])
content_view = r'''import SwiftUI

struct ContentView: View {
    @State private var homeBarStatus = "等待操作"
    @State private var respringStatus = ""
    @State private var isShowingRespringConfirm = false

    var body: some View {
        NavigationView {
            VStack(spacing: 24) {
                Button {
                    let path = "/System/Library/PrivateFrameworks/MaterialKit.framework/Assets.car"
                    homeBarStatus = execFile(path) ? "执行完成" : "执行失败"
                } label: {
                    Label("隐藏白条", systemImage: "arrow.down.to.line.compact")
                        .font(.headline)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 14)
                }
                .buttonStyle(.borderedProminent)

                Text(homeBarStatus)
                    .font(.footnote)
                    .foregroundColor(.secondary)

                Button {
                    isShowingRespringConfirm = true
                } label: {
                    Label("注销", systemImage: "arrow.clockwise.circle")
                        .font(.headline)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 14)
                }
                .buttonStyle(.bordered)

                if !respringStatus.isEmpty {
                    Text(respringStatus)
                        .font(.footnote)
                        .foregroundColor(.secondary)
                        .multilineTextAlignment(.center)
                }

                Spacer()
            }
            .padding(24)
            .navigationTitle("隐藏白条")
            .confirmationDialog("确认注销桌面？", isPresented: $isShowingRespringConfirm, titleVisibility: .visible) {
                Button("立即注销", role: .destructive) {
                    let result = backboard_respring()
                    respringStatus = result == 0
                        ? "已发送 SpringBoard 注销请求"
                        : "注销失败（错误码：\\(result)）。当前安装环境可能没有结束 SpringBoard 进程的权限。"
                }
                Button("取消", role: .cancel) { }
            } message: {
                Text("重新加载 SpringBoard，不会重启整台设备。")
            }
        }
        .navigationViewStyle(.stack)
        .preferredColorScheme(.dark)
    }
}
'''
(root / "mdc0/ContentView.swift").write_text(content_view, encoding="utf-8")

# Keep the original HideHomeBarView source localized as well, even though the
# simplified root view directly invokes its existing C exploit entry point.
home = root / "mdc0/Modules/HideHomeBarView.swift"
if home.exists():
    home.write_text(home.read_text(encoding="utf-8").replace('Button("Apply")', 'Button("应用")').replace('"Success" : "Failed"', '"成功" : "失败"').replace('title: "Hide Home Bar"', 'title: "隐藏白条"'), encoding="utf-8")

# The original project declares this bridge but never implemented it.
# Add an in-process helper: spawn the iOS killall utility and return its real
# exit result. No URL scheme, downloaded payload, or companion app is used.
poc = root / "mdc0/poc.c"
src = poc.read_text(encoding="utf-8")
if "int backboard_respring(void)" not in src:
    src += r'''

#include <errno.h>
#include <spawn.h>
#include <sys/wait.h>

extern char **environ;

int backboard_respring(void) {
    pid_t child = 0;
    char *argv[] = {"killall", "-TERM", "SpringBoard", NULL};
    int spawn_error = posix_spawn(&child, "/usr/bin/killall", NULL, NULL, argv, environ);
    if (spawn_error != 0) return spawn_error;

    int status = 0;
    if (waitpid(child, &status, 0) < 0) return errno;
    if (WIFEXITED(status) && WEXITSTATUS(status) == 0) return 0;
    if (WIFEXITED(status)) return WEXITSTATUS(status) == 0 ? 0 : EPERM;
    return ECHILD;
}
'''
    poc.write_text(src, encoding="utf-8")

# Fail the build if any legacy module menu or external respring fallback remains
view = (root / "mdc0/ContentView.swift").read_text(encoding="utf-8")
assert view.count('Label("隐藏白条"') == 1
assert view.count('Label("注销"') == 1
assert "ModuleCard" not in view and "GitHubUpdater" not in view
assert "respring://" not in view and "fetchAndOpenRespringAssetFromGitHub" not in view
assert "int backboard_respring(void)" in poc.read_text(encoding="utf-8")
print("Validated: exactly two root actions; no legacy module menu or external Respring dependency.")
