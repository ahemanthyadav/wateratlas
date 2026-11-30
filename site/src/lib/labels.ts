export const SOURCE: Record<string, string> = {
	GW: 'Groundwater (wells)',
	GWP: 'Groundwater bought from another utility',
	SW: 'Surface water (rivers, lakes, reservoirs)',
	SWP: 'Surface water bought from another utility',
	GU: 'Groundwater influenced by surface water',
	GUP: 'Bought groundwater influenced by surface water'
};
export const SOURCE_SHORT: Record<string, string> = {
	GW: 'Groundwater', GWP: 'Purchased groundwater', SW: 'Surface water',
	SWP: 'Purchased surface water', GU: 'Groundwater (surface-influenced)',
	GUP: 'Purchased groundwater (surface-influenced)'
};
export const OWNER: Record<string, string> = {
	L: 'Local government', P: 'Private', F: 'Federal government',
	S: 'State government', N: 'Tribal government', M: 'Public/private'
};
export const TYPE: Record<string, string> = {
	CWS: 'Community water system',
	NTNCWS: 'Serves the same people regularly (school, workplace)',
	TNCWS: 'Serves passers-by (campground, restaurant, rest stop)'
};
/** SDWIS population size classes (POP_CAT_5). */
export const SIZE: Record<string, string> = {
	'1': 'very small (500 people or fewer)',
	'2': 'small (501 to 3,300 people)',
	'3': 'medium (3,301 to 10,000 people)',
	'4': 'large (10,001 to 100,000 people)',
	'5': 'very large (more than 100,000 people)'
};
export const STATE_NAMES: Record<string, string> = {
	AL: 'Alabama', AK: 'Alaska', AZ: 'Arizona', AR: 'Arkansas', CA: 'California', CO: 'Colorado',
	CT: 'Connecticut', DE: 'Delaware', DC: 'District of Columbia', FL: 'Florida', GA: 'Georgia',
	HI: 'Hawaii', ID: 'Idaho', IL: 'Illinois', IN: 'Indiana', IA: 'Iowa', KS: 'Kansas', KY: 'Kentucky',
	LA: 'Louisiana', ME: 'Maine', MD: 'Maryland', MA: 'Massachusetts', MI: 'Michigan', MN: 'Minnesota',
	MS: 'Mississippi', MO: 'Missouri', MT: 'Montana', NE: 'Nebraska', NV: 'Nevada', NH: 'New Hampshire',
	NJ: 'New Jersey', NM: 'New Mexico', NY: 'New York', NC: 'North Carolina', ND: 'North Dakota',
	OH: 'Ohio', OK: 'Oklahoma', OR: 'Oregon', PA: 'Pennsylvania', RI: 'Rhode Island',
	SC: 'South Carolina', SD: 'South Dakota', TN: 'Tennessee', TX: 'Texas', UT: 'Utah', VT: 'Vermont',
	VA: 'Virginia', WA: 'Washington', WV: 'West Virginia', WI: 'Wisconsin', WY: 'Wyoming',
	PR: 'Puerto Rico'
};
