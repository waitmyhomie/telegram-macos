P=packages/TelegramCoreBackend/Sources/TelegramEngineBackend
try() {
  swift build --build-system native --target TelegramEngineBackend --package-path packages/TelegramCoreBackend --scratch-path .build/n -Xswiftc -continue-building-after-errors -Xcxx -D_ALLOW_COMPILER_AND_STL_VERSION_MISMATCH > n.log 2>&1; r=$?
  echo "FACT all == $1 exit=$r $(date +%T)"
  grep -aE "^[1-9][0-9]*\.[[:space:]]|Assertion|error:" n.log | grep -v "Swift version\|effective version\|SwiftCompile normal" | cut -c1-900 | sort | uniq -c | sort -rn | head -40 | sed "s/^/FACT all /"
}
try base
python .github/try.py struct; git diff --stat -- $P; try struct
git checkout -- $P
python .github/try.py optional; git diff --stat -- $P; try optional
