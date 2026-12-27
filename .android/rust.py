from pathlib import Path
import re
def edit(p,f): s=Path(p).read_text(); n=f(s); assert n!=s,p; Path(p).write_text(n)
for p in ('packages/BoundedInflate/Sources/ZipArchive/ZipFile.swift','packages/ChatExportUI/Sources/ExportArchive/ExportFiles.swift','packages/FoundationUtils/Sources/FoundationUtils/SunTimes.swift'):
    edit(p,lambda s:'import Android\n'+re.sub(r'\bFoundation\.(read|close|write|sin|cos|atan2)\(',r'Android.\1(',s))
h='packages/Loom/Devkit/android/host/'
edit(h+'Cargo.toml',lambda s:s.replace('[dependencies]\n','[dependencies]\ntelegram-rust = { path = "'+str(Path('rust/app').resolve())+'" }\n',1))
edit(h+'src/lib.rs',lambda s:s+'\npub use telegram_rust;\n')
edit('packages/TelegramHost/Android/build.sh',lambda s:s.replace('build --release --locked -p loomhost','build --release -p loomhost'))
edit('packages/WebAppUI/Sources/MiniAppSecurity/MiniAppBridgeRules.swift',lambda s:s.replace('miniAppBoolClass !== miniAppNumClass','ObjectIdentifier(miniAppBoolClass) != ObjectIdentifier(miniAppNumClass)').replace('type(of: n) === miniAppBoolClass','ObjectIdentifier(type(of: n)) == ObjectIdentifier(miniAppBoolClass)'))
only='[.unsafeFlags(["-L", %s], .when(platforms: [.linux])), .linkedLibrary("loom_bridge", .when(platforms: [.linux]))]'
edit('packages/Loom/Package.swift',lambda s:s.replace('let programLink: [LinkerSetting] = portableOnly ? [] :','let programLink: [LinkerSetting] = portableOnly ? '+only%'rustLibrary'+' :',1))
edit('packages/TelegramRust/Package.swift',lambda s:s.replace('isInsideWindowLibrary ? [] : link','isInsideWindowLibrary ? '+only%'library'+' : link',1))
