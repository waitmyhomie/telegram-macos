import sys
p='packages/TelegramCoreBackend/Sources/TelegramEngineBackend/LoomAppDataAccountBackend.swift'
s=open(p,encoding='utf-8',newline='').read()
def swap(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
old='public typealias ProfileAccess = (observe: Profile, perform: (LoomCall, LoomProfileCommand) -> Void, birthday: (LoomCall, Int?) -> (Bool, TelegramBirthday?))'
if sys.argv[1]=='struct':
    swap(old,'''public struct ProfileAccess {
        let observe: Profile, perform: (LoomCall, LoomProfileCommand) -> Void, birthday: (LoomCall, Int?) -> (Bool, TelegramBirthday?)
        public init(observe: @escaping Profile, perform: @escaping (LoomCall, LoomProfileCommand) -> Void, birthday: @escaping (LoomCall, Int?) -> (Bool, TelegramBirthday?)) {
            self.observe = observe
            self.perform = perform
            self.birthday = birthday
        }
    }''')
else:
    swap(old,old.replace('(Bool, TelegramBirthday?))','TelegramBirthday??)'))
    swap('guard let (allowed, birthday) = hooks.profile?.birthday(call, inputDate), allowed else','guard let profile = hooks.profile, case .some(let birthday) = profile.birthday(call, inputDate) else')
open(p,'w',encoding='utf-8',newline='').write(s)
