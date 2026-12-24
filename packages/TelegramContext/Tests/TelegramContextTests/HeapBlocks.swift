import Foundation

func heapBlocks() -> Int {
    #if canImport(Darwin)
    var statistics = malloc_statistics_t()
    malloc_zone_statistics(nil, &statistics)
    return Int(statistics.blocks_in_use)
    #else
    return 0
    #endif
}
