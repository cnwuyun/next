const listeners = new Map();

export const state = {
  month: null,
  months: [],
  customers: [],
  products: [],
  threshold: 0,
};

export function on(event, handler) {
  if (!listeners.has(event)) listeners.set(event, new Set());
  listeners.get(event).add(handler);
  return () => listeners.get(event)?.delete(handler);
}

export function emit(event, detail) {
  (listeners.get(event) || []).forEach((handler) => {
    try {
      handler(detail);
    } catch (error) {
      console.error(error);
    }
  });
}

export function monthLabel(month) {
  if (!month) return "";
  const [year, mon] = month.split("-");
  return `${year}年${Number(mon)}月`;
}
