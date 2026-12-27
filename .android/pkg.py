f='packages/TelegramHost/Package.swift'; s=open(f,encoding='utf-8').read()
def sub(a,b):
    global s; assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
N='androidLibrary == nil ? '
sub('= [.product(name: "PlatformLinux", package: "PlatformServices")]','= '+N+'[.product(name: "PlatformLinux", package: "PlatformServices")] : []')
sub('= [.product(name: "LinuxServices", package: "LinuxServices")]','= '+N+'[.product(name: "LinuxServices", package: "LinuxServices")] : []')
sub('= [.product(name: "SecurityKeyFixtures", package: "PlatformServices")]','= '+N+'[.product(name: "SecurityKeyFixtures", package: "PlatformServices")] : []')
sub('= [.package(name: "LinuxServices", path: "../LinuxServices")]','= '+N+'[.package(name: "LinuxServices", path: "../LinuxServices")] : []')
sub('services + [.product(name: "LinuxServices", package: "LinuxServices"), .product(name: "LinuxPortal", package: "LoomDesktop")]','services + ('+N+'[.product(name: "LinuxServices", package: "LinuxServices"), .product(name: "LinuxPortal", package: "LoomDesktop")] : [])')
i=s.index('let helperPackages = ['); j=s.index('\n',i)
s=s[:i]+'let helperPackages: [String] = '+N+s[i+len('let helperPackages = '):j]+' : []'+s[j:]
sub('let helperTests: [Target.Dependency] = [\n','let allHelperTests: [Target.Dependency] = [\n')
k=s.index('#endif',s.index('let allHelperTests'))
s=s[:k]+'let helperTests: [Target.Dependency] = '+N+'allHelperTests : []\n'+s[k:]
open(f,'w',encoding='utf-8',newline='').write(s)
