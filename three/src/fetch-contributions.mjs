// Fetches the last year of contributions via GraphQL into data/contributions.json.
// Needs GITHUB_TOKEN (the Actions token works for public contribution data).
import { writeFileSync, mkdirSync } from 'node:fs';

const login = process.env.GH_LOGIN;
const token = process.env.GITHUB_TOKEN;
if (!login || !token) throw new Error('GH_LOGIN and GITHUB_TOKEN are required');

const query = `query($login:String!){ user(login:$login){ contributionsCollection{ contributionCalendar{
  totalContributions weeks{ contributionDays{ date weekday contributionCount } } } } } }`;

const res = await fetch('https://api.github.com/graphql', {
  method: 'POST',
  headers: { Authorization: `bearer ${token}`, 'Content-Type': 'application/json', 'User-Agent': 'profile-three' },
  body: JSON.stringify({ query, variables: { login } }),
});
if (!res.ok) throw new Error(`GraphQL HTTP ${res.status}: ${await res.text()}`);
const json = await res.json();
if (json.errors) throw new Error(JSON.stringify(json.errors));

const cal = json.data.user.contributionsCollection.contributionCalendar;
const weeks = cal.weeks.map(w => w.contributionDays.map(d => ({ date: d.date, weekday: d.weekday, count: d.contributionCount })));
const days = weeks.flat();
const fmt = d => new Date(d + 'T00:00:00Z').toLocaleDateString('en-US', { month: 'short', year: 'numeric', timeZone: 'UTC' });
const out = { login, total: cal.totalContributions, range: `${fmt(days[0].date)} – ${fmt(days.at(-1).date)}`, weeks };

mkdirSync(new URL('../data/', import.meta.url), { recursive: true });
writeFileSync(new URL('../data/contributions.json', import.meta.url), JSON.stringify(out));
console.log(`fetched ${days.length} days, ${cal.totalContributions} contributions`);
