/**
 * Product identity — the single place a name, a repository or a public URL is
 * chosen.
 *
 * WHY THIS FILE EXISTS. The app used to point at the upstream project for its
 * update feed, its model catalog and its help links. This build is its own
 * project: moving it to another repository or another domain must be an edit
 * here, not a hunt through the main process and the renderer.
 *
 * Nothing in here may grow a dependency: it is imported by the main process,
 * the preload script and the renderer, and it must stay safe in all three.
 */

/** What the product is called on screen and in the About panel. */
export const APP_NAME = 'Minions';

/** `owner/name` on GitHub. Every public URL below derives from it. */
export const REPO = 'pixu1980/minions';

export const GITHUB_URL = `https://github.com/${REPO}`;

/** The release feed the update check polls, and the page a notice opens. */
export const RELEASES_URL = `${GITHUB_URL}/releases`;
export const RELEASES_LATEST_URL = `${RELEASES_URL}/latest`;

/** Docs live in this repository, so their raw files are always in step with the
 *  build. `model-catalog.json` and `hero.json` are read from here. */
export const RAW_DOCS_BASE = `https://raw.githubusercontent.com/${REPO}/main/docs`;

/** Source files a help link can point at until the site ships on its own domain. */
export const SOURCE_BASE = `${GITHUB_URL}/blob/main`;

/** User agent for outbound HTTP. One token, no product version, no platform. */
export const USER_AGENT = 'minions';

/** The bot's handle in Slack: what `/invite @...` takes. Slack allows a to z,
 *  0 to 9, and - _ . in it. */
export const SLACK_BOT_HANDLE = 'minions';
