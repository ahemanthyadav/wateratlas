// Postcode search for country sections (docs/INTERNATIONAL.md, "Postcode search").
// Each country with openly licensed postcode data exports intl/<cc>/postcodes.json;
// the lookup runs in the browser, so a postcode typed here is never sent anywhere.
import { dataUrl } from '$lib/data';
import { live } from '$lib/intl/countries';

/** One place a postcode leads to: [site path, label, optional short note]. Best first. */
export type Target = [href: string, label: string, note?: string];

export interface PostcodeFile {
	/** Local name, e.g. "code postal", "postnummer", "PIN code". */
	name: string;
	/** Regular expression a normalised postcode must match, e.g. "^\\d{5}$". */
	pattern: string;
	/** Keep only the first N characters after normalising (Canada: the 3-character FSA). */
	prefix?: number;
	/** Shown as a placeholder hint, e.g. "75011". */
	example: string;
	/** Optional sentence shown with every result, e.g. "Only the first three characters are used." */
	note?: string;
	codes: Record<string, Target[]>;
}

const cache = new Map<string, Promise<PostcodeFile | null>>();

export function loadPostcodes(cc: string): Promise<PostcodeFile | null> {
	if (!cache.has(cc)) {
		cache.set(cc, fetch(dataUrl(`intl/${cc}/postcodes.json`))
			.then((r) => (r.ok ? (r.json() as Promise<PostcodeFile>) : null))
			.catch(() => null));
	}
	return cache.get(cc)!;
}

/** Uppercase, no spaces or dashes; then the country's prefix rule. */
export function normalise(f: PostcodeFile, q: string): string {
	const s = q.trim().toUpperCase().replace(/[\s-]/g, '');
	return f.prefix ? s.slice(0, f.prefix) : s;
}

/** null: the text does not look like a postcode. []: it does, but no area is known. */
export function lookup(f: PostcodeFile, q: string): { code: string; targets: Target[] } | null {
	const code = normalise(f, q);
	if (!new RegExp(f.pattern).test(code)) return null;
	return { code, targets: f.codes[code] ?? [] };
}

/** Countries whose postcode format fits the typed text (from countries.ts, no download). */
/** `exact`: the whole code was matched (no prefix truncation), so it outranks a prefix guess. */
export function candidates(q: string): { cc: string; name: string; label: string; exact: boolean }[] {
	const raw = q.trim().toUpperCase().replace(/[\s-]/g, '');
	if (!raw || raw.length > 8 || !/\d/.test(raw)) return [];
	return live().flatMap((c) => {
		const p = c.postcode;
		if (!p || (p.lengths && !p.lengths.includes(raw.length))) return [];
		const code = p.prefix ? raw.slice(0, p.prefix) : raw;
		return new RegExp(p.pattern).test(code) ? [{ cc: c.cc, name: c.name, label: p.name, exact: !p.prefix || code === raw }] : [];
	});
}
