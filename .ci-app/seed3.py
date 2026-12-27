p='packages/TelegramHelpers/Sources/TelegramHelpers/OfflineAccountSeed.swift'
s=open(p,encoding='utf-8').read()
s=s.replace('''        Item(id: 9_104, fixture: "round.mp4")
''','''        Item(id: 9_104, fixture: "round.mp4"),
        Item(id: 9_201, fixture: "songb.m4a"),
        Item(id: 9_202, fixture: "voicea.m4a"),
        Item(id: 9_203, fixture: "voiceb.m4a")
''',1)
a='        let _ = transaction.addMessages(messages, location: .UpperHistoryBlock)\n        transaction.closeHistoryRange(peerId: friendId, threadId: nil'
assert s.count(a)==1
s=s.replace(a,'''        func lab(_ id: Int64, _ fixture: String, _ mime: String, _ attribute: TelegramMediaFileAttribute, _ tags: MessageTags) {
            let number = Int32(messages.count + 1)
            messages.append(StoreMessage(id: MessageId(peerId: friendId, namespace: Namespaces.Message.Cloud, id: number), customStableId: nil, globallyUniqueId: nil, groupingKey: nil, threadId: nil, timestamp: now - 3600 + number * 60, flags: [.Incoming], tags: tags, globalTags: [], localTags: [], forwardInfo: nil, authorId: friendId, text: "", attributes: tags == [.music] ? [] : [ConsumableContentMessageAttribute(consumed: false)], media: [file(Item(id: id, fixture: fixture), mimeType: mime, size: size(fixture), attributes: [attribute, .FileName(fileName: fixture)])]))
        }
        let wave = Data((0 ..< 63).map { UInt8(truncatingIfNeeded: $0 &* 37 &+ 11) })
        lab(9_201, "songb.m4a", "audio/mp4", .Audio(isVoice: false, duration: 12, title: "Second Tune", performer: "Media Lab", waveform: nil), [.music])
        lab(9_202, "voicea.m4a", "audio/mp4", .Audio(isVoice: true, duration: 12, title: nil, performer: nil, waveform: wave), [.voiceOrInstantVideo])
        lab(9_203, "voiceb.m4a", "audio/mp4", .Audio(isVoice: true, duration: 12, title: nil, performer: nil, waveform: wave), [.voiceOrInstantVideo])
        lab(9_104, "round.mp4", "video/mp4", .Video(duration: 10, size: PixelDimensions(width: 384, height: 384), flags: [.instantRoundVideo], preloadSize: nil, coverTime: nil, videoCodec: nil), [.voiceOrInstantVideo])
'''+a,1)
open(p,'w',encoding='utf-8').write(s)
