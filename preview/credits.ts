// Money on every page is CREDITS (1,000 credits = $1 for now): this is the one function that says a cost. The rate comes from the app (settings.credits_per_dollar).
let perDollar = 1000;
export function setRate(n: unknown) { if (typeof n === "number" && n > 0) perDollar = n; }
/** credits as words: "1,300 credits", "1 credit", "under 1 credit", nothing as `none` */
export function credits(c: number, none = "free"): string { return !(c > 0) ? none : c < 1 ? "under 1 credit" : Math.round(c) === 1 ? "1 credit" : `${Math.round(c).toLocaleString("en-US")} credits`; }
/** a cost the app measured in dollars, said in credits */
export const cr = (dollars: number, none = "free") => credits((dollars || 0) * perDollar, none);
export const perDollarNow = () => perDollar;
