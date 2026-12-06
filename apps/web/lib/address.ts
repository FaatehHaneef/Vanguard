/**
 * The page part of an address the test browser visited, e.g. "/callback.html".
 * The browser reaches the test sites at internal addresses (http://localhost:3101 on
 * the server), which mean nothing to a viewer, so pages show the site's name and
 * this path instead.
 */
export function pagePath(url: string | null | undefined): string {
  if (!url) return "";
  try {
    const parsed = new URL(url);
    return `${parsed.pathname}${parsed.search}${parsed.hash}`;
  } catch {
    return url;
  }
}
