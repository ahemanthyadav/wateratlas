// Shapes of the files in /v1/, written by pipeline/export.py. The exporter
// drops empty values, so every optional field may be missing: treat missing
// as null / false.

export interface Meta {
	built: string;
	sdwis_quarter: string;
	sdwis_asof: string;
	recent_since: string;
	changes_since: string;
	ucmr5_through: string;
	national: {
		counties: number; systems: number; cws: number; cws_pop: number;
		cws_act: number; cws_watch: number; cws_mcl5: number; cws_hb5: number; cws_lead_over: number;
		pfas_tested: number; pfas_over: number; new_hb_violations: number;
	};
}

export interface County {
	fips: string; state: string; state_name?: string; name: string; full_name: string;
	population?: number;
	n_cws: number; n_noncommunity: number; cws_pop: number;
	surface_pct?: number;
	act_systems: number; act_pop_pct?: number; watch_systems: number;
	mcl5_systems: number; mcl5_pop_pct?: number;
	hb5_systems: number; hb5_violations: number; hb5_pop_pct?: number;
	open_hb_systems: number; open_hb_pop_pct?: number;
	lead_tested_systems: number; lead_over_systems: number; lead_over_pop_pct?: number;
	pfas_tested_systems: number; pfas_detected_systems: number; pfas_over_systems: number;
	pfas_over_pop_pct?: number;
	private_well_pct?: number;
}

export interface Violation {
	what?: string; kind?: string; cat?: string; code?: string;
	paperwork?: boolean; status?: string; date?: string; fixed?: string; new?: boolean;
}

export interface Pfas { c: string; max_ppt: number; hits: number; n: number; limit_ppt?: number; over?: boolean }

export type Status = 'act' | 'watch' | 'ok';

/** One measured or reported level, with the legal limit it is compared to. */
export interface Level {
	name: string; unit: string; limit?: number; v: number; vmax?: number;
	/** 'latest' single result, 'average' of n tests in a year, or 'highest' sample. */
	basis: 'latest' | 'average' | 'highest';
	when?: string; n?: number; hits?: number;
	trend?: { y: number; v: number }[];
}

/** One row of the "what's in the water" panel (pipeline/quality.py). */
export interface Quality {
	k: string; label: string; state: Status | 'unknown';
	levels?: Level[];
	n?: number; open?: number; last?: string; detected?: number; names?: string[];
}

/** Flags shared by the county list entry and the full utility record. */
export interface SystemFlags {
	pwsid: string; name: string; type: string; src?: string; owner?: string;
	pop?: number; conns?: number; wholesale?: boolean; phone?: string;
	n_counties?: number; status?: Status;
	viol5_n?: number; hb5_n?: number; mcl5_n?: number; open_n?: number; open_hb_n?: number;
	pb90_ppb?: number; pb90_date?: string; lead_over?: boolean;
	pfas_tested?: boolean; pfas_detected?: boolean; pfas_over?: boolean;
	viols?: Violation[]; pfas?: Pfas[];
}

export interface CountySystem extends SystemFlags {
	pop_here?: number; school?: boolean; mapped?: boolean; buys_from?: string[];
}

export interface CountyFile { county: County; systems: CountySystem[] }

export interface Peer {
	state: string; pop_cat: string; n: number; mcl5_pct: number; hb5_pct: number;
	lead_tested?: number; lead_over_pct?: number; pb90_median_ppb?: number;
	pfas_tested?: number; pfas_over_pct?: number;
}

export interface Related { pwsid?: string; name: string; pop?: number; page?: boolean }

export interface Change { kind: string; date?: string; hb?: boolean; what?: string; detail?: string }

export interface SystemFile extends SystemFlags {
	state?: string; pop_cat?: string; city?: string; hb_all_n?: number; pfas_last_date?: string;
	quality?: Quality[];
	counties?: { fips: string; name: string; state: string; share: number }[];
	by_year?: { y: number; hb: number; other: number }[];
	lead?: { d: string; ppb: number }[];
	buys_from?: Related[]; sells_to?: Related[]; sells_to_n?: number;
	sources?: { wells?: number; intakes?: number; springs?: number };
	zips?: string[]; bbox?: [number, number, number, number];
	changes?: Change[];
	peers?: { state?: Peer; us?: Peer };
}

export interface StateFile { state: string; name: string; counties: County[] }

export interface ChangesFile {
	since: string; through: string;
	items: { pwsid: string; name: string; state?: string; county?: string; fips?: string; pop?: number; date?: string; what?: string; detail?: string }[];
}
