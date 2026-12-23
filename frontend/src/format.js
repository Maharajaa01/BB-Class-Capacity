export const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
export const DAY_NAMES = { Mon: 'Monday', Tue: 'Tuesday', Wed: 'Wednesday', Thu: 'Thursday', Fri: 'Friday', Sat: 'Saturday', Sun: 'Sunday' }

/** "16:30" -> "4:30 PM" */
export function time12(hhmm) {
  if (!hhmm) return ''
  const [h, m] = hhmm.split(':').map(Number)
  const suffix = h >= 12 ? 'PM' : 'AM'
  return `${((h + 11) % 12) + 1}:${String(m).padStart(2, '0')} ${suffix}`
}

export const timeRange = (a, b) => `${time12(a)} – ${time12(b)}`

/** ['Mon'..'Sat'] -> "Mon–Sat"; ['Mon','Wed'] -> "Mon, Wed"; all seven -> "Every day". */
export function dayRange(days = []) {
  const idx = DAYS.map((d) => days.includes(d))
  if (idx.every(Boolean)) return 'Every day'
  const parts = []
  let i = 0
  while (i < 7) {
    if (!idx[i]) { i++; continue }
    let j = i
    while (j + 1 < 7 && idx[j + 1]) j++
    parts.push(j - i >= 2 ? `${DAYS[i]}–${DAYS[j]}` : j > i ? `${DAYS[i]}, ${DAYS[j]}` : DAYS[i])
    i = j + 1
  }
  return parts.join(', ')
}

export const plural = (n, one, many = `${one}s`) => `${n} ${n === 1 ? one : many}`

export const classLabel = (c) => `${c.standard} · ${c.batch}`

/** Same rule as capacity.fit on the server: regular seats first, then the extra benches. */
export function fit(students, seats, extraSeats = 0) {
  const max = seats + extraSeats
  return {
    students,
    seats,
    max_seats: max,
    free: seats - students,
    free_max: max - students,
    status: students <= seats ? 'ok' : students <= max ? 'tight' : 'over',
  }
}

/** "7 short · 1 long · 1 extra" */
export function benchSummary(r) {
  const parts = []
  if (r.short_benches) parts.push(`${r.short_benches} short`)
  if (r.long_benches) parts.push(`${r.long_benches} long`)
  if (r.extra_benches) parts.push(`${r.extra_benches} extra`)
  return parts.join(' · ') || 'No benches'
}

export function ago(stamp) {
  if (!stamp) return 'never'
  const then = new Date(stamp.replace(' ', 'T'))
  const minutes = Math.round((Date.now() - then.getTime()) / 60000)
  if (Number.isNaN(minutes)) return ''
  if (minutes < 1) return 'just now'
  if (minutes < 60) return `${minutes} min ago`
  const hours = Math.round(minutes / 60)
  return hours < 24 ? `${hours} h ago` : then.toLocaleDateString()
}
