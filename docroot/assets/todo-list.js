export function listByDate(todoItems) {
  return Object.entries(todoItems).sort(([idA, [, dateA]], [idB, [, dateB]]) => {
    // 受理日時は固定長のUTC文字列。日時が同じ場合はUUIDで比較する。
    const keyA = dateA + idA
    const keyB = dateB + idB
    if (keyA < keyB) return -1
    if (keyA > keyB) return 1
    return 0
  })
}
// vi: se ts=2 sw=2 et:
