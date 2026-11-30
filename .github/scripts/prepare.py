#!/usr/bin/env python3
"""Prepare the two-button Chinese MDC0 app and use the supplied PosterBoard respring helper."""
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
                        ? "已启动注销组件"
                        : "注销组件启动失败（错误码：\\(result)）"
                }
                Button("取消", role: .cancel) { }
            } message: {
                Text("调用随应用内置的 PosterBoard 注销组件。")
            }
        }
        .navigationViewStyle(.stack)
        .preferredColorScheme(.dark)
    }
}
'''
(root / "mdc0/ContentView.swift").write_text(content_view, encoding="utf-8")

home = root / "mdc0/Modules/HideHomeBarView.swift"
if home.exists():
    home.write_text(home.read_text(encoding="utf-8").replace('Button("Apply")', 'Button("应用")').replace('"Success" : "Failed"', '"成功" : "失败"').replace('title: "Hide Home Bar"', 'title: "隐藏白条"'), encoding="utf-8")

poc = root / "mdc0/poc.c"
src = poc.read_text(encoding="utf-8")
marker = "/* SUPPLIED_POSTERBOARD_RESpring_API */"
if marker not in src:
    src += r"""

/* SUPPLIED_POSTERBOARD_RESpring_API */
#include <errno.h>
#include <limits.h>
#include <mach-o/dyld.h>
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

extern char **environ;

/* Launch the supplied PosterBoard helper bundled beside the host executable. */
int backboard_respring(void) {
    uint32_t size = 0;
    (void)_NSGetExecutablePath(NULL, &size);
    if (size == 0) return EINVAL;

    char *executable = (char *)calloc((size_t)size + 1, 1);
    if (!executable) return ENOMEM;
    if (_NSGetExecutablePath(executable, &size) != 0) {
        free(executable);
        return EINVAL;
    }

    char *last_slash = strrchr(executable, '/');
    if (!last_slash) {
        free(executable);
        return EINVAL;
    }
    *last_slash = '\0';

    char helper[PATH_MAX];
    int written = snprintf(helper, sizeof(helper), "%s/RespringAPI.app/PosterBoard", executable);
    free(executable);
    if (written < 0 || (size_t)written >= sizeof(helper)) return ENAMETOOLONG;
    if (access(helper, X_OK) != 0) return errno;

    pid_t child = 0;
    char *argv[] = {helper, NULL};
    int spawn_error = posix_spawn(&child, helper, NULL, NULL, argv, environ);
    if (spawn_error != 0) return spawn_error;

    int status = 0;
    if (waitpid(child, &status, 0) < 0) return errno;
    if (WIFEXITED(status)) return WEXITSTATUS(status);
    if (WIFSIGNALED(status)) return 128 + WTERMSIG(status);
    return ECHILD;
}
"""
    poc.write_text(src, encoding="utf-8")

view = (root / "mdc0/ContentView.swift").read_text(encoding="utf-8")
assert view.count('Label("隐藏白条"') == 1
assert view.count('Label("注销"') == 1
assert "ModuleCard" not in view and "GitHubUpdater" not in view
assert "respring://" not in view and "fetchAndOpenRespringAssetFromGitHub" not in view
assert marker in poc.read_text(encoding="utf-8")
assert "killall" not in poc.read_text(encoding="utf-8")
print("Validated: two actions only; logout invokes bundled PosterBoard executable.")
