// Semantic colour helpers (aligned with BB Helpdesk & BB HRMS).
export const tones = {
  brand: { badge: 'bg-brand-50 text-brand-700 ring-brand-200', tile: 'bg-brand-50 text-brand-600', solid: 'bg-brand-600 text-white' },
  ok: { badge: 'bg-emerald-50 text-emerald-700 ring-emerald-200', tile: 'bg-emerald-50 text-emerald-600', solid: 'bg-emerald-600 text-white' },
  warn: { badge: 'bg-amber-50 text-amber-800 ring-amber-200', tile: 'bg-amber-50 text-amber-600', solid: 'bg-amber-500 text-white' },
  bad: { badge: 'bg-rose-50 text-rose-700 ring-rose-200', tile: 'bg-rose-50 text-rose-600', solid: 'bg-rose-600 text-white' },
  neutral: { badge: 'bg-ink-100 text-ink-700 ring-ink-200', tile: 'bg-ink-100 text-ink-600', solid: 'bg-ink-700 text-white' },
}

export const tone = (name) => tones[name] || tones.brand
