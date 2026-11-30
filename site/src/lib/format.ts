export const num = (n: number | null | undefined): string =>
	n == null ? '–' : Math.round(n).toLocaleString('en-US');

export const pct = (n: number | null | undefined): string =>
	n == null ? '–' : (n > 0 && n < 1 ? '<1' : String(Math.round(n))) + '%';

/** "FLINT, CITY OF" -> "Flint, City Of". SDWIS names are upper case. */
export const title = (s: string | null | undefined): string =>
	String(s ?? '')
		.toLowerCase()
		.replace(/(^|[\s\-/(.&])([a-z])/g, (_m, a: string, b: string) => a + b.toUpperCase());

export const monthYear = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-US', { year: 'numeric', month: 'short' }) : '';

export const longDate = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' }) : '';

export const plural = (n: number, one: string, many = one + 's'): string => (n === 1 ? one : many);
