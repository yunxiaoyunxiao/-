import SwiftUI
import UIKit

@main
struct HiddenHomeBarApp: App {
    var body: some Scene {
        WindowGroup { MainView() }
    }
}

struct MainView: View {
    @State private var status = "准备就绪"
    @State private var showingRespringAlert = false

    var body: some View {
        VStack(spacing: 22) {
            Image(systemName: "rectangle.bottomthird.inset.filled")
                .font(.system(size: 52, weight: .medium))
                .foregroundStyle(.tint)
            Text("隐藏白条").font(.largeTitle.bold())
            Button {
                let path = "/System/Library/PrivateFrameworks/MaterialKit.framework/Assets.car"
                let result = path.withCString { poc(UnsafeMutablePointer(mutating: $0)) }
                status = result == 0 ? "隐藏白条补丁已写入，请注销生效" : "补丁执行失败（\(result)）"
            } label: {
                Label("隐藏白条", systemImage: "rectangle.bottomthird.inset.filled")
                    .frame(maxWidth: .infinity).padding(.vertical, 7)
            }
            .buttonStyle(.borderedProminent)
            Button {
                guard let url = URL(string: "respring://") else { return }
                if UIApplication.shared.canOpenURL(url) {
                    UIApplication.shared.open(url)
                } else {
                    showingRespringAlert = true
                }
            } label: {
                Label("注销", systemImage: "arrow.clockwise")
                    .frame(maxWidth: .infinity).padding(.vertical, 7)
            }
            .buttonStyle(.bordered)
            Text(status).font(.footnote).foregroundStyle(.secondary).multilineTextAlignment(.center)
        }
        .padding(28)
        .alert("未检测到注销组件", isPresented: $showingRespringAlert) {
            Button("知道了", role: .cancel) {}
        } message: {
            Text("当前按钮会调用 respring://。系统普通 App 沙盒无法直接重启 SpringBoard；需要配套注销组件。下一步会验证并集成可用方案。")
        }
    }
}