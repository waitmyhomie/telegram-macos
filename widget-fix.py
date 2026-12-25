import sys
p=sys.argv[1]; s=open(p,encoding='utf8',newline='').read().replace('\r\n','\n')
old='#elseif !os(macOS)\n    missing.append("Linux")\n#endif'
new='''#elseif os(Windows)
    let packages = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
    let loom = packages.appendingPathComponent("Loom").appendingPathComponent("Package.swift")
    let sandbox = packages.deletingLastPathComponent().appendingPathComponent("third-party").appendingPathComponent("widget-sandbox").appendingPathComponent("Package.swift")
    if (try? String(contentsOf: loom, encoding: .utf8)) == nil {
        missing.append("Loom")
    }
    if (try? String(contentsOf: sandbox, encoding: .utf8))?.contains("#if os(macOS)") != true {
        missing.append("widget-sandbox")
    }
#elseif !os(macOS)
    missing.append("Linux or Windows")
#endif'''
assert s.count(old)==1
open(p,'w',encoding='utf8',newline='').write(s.replace(old,new))
