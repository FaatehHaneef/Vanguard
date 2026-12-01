/**
 * Cover art for the site cards: one building per test site, 24 pixels wide, drawn in the
 * same row-string format as the characters. The scene around it (dusk sky, stars, ground)
 * is drawn by SiteCover. Display only: what a site is and does comes from the API.
 */

export type Ground = "street" | "water" | "table";

export type SiteArt = {
  rows: readonly string[];
  palette: Record<string, string>;
  ground: Ground;
};

/** Colours every building shares. "G" pixels are lit windows and glow on hover. */
const BASE: Record<string, string> = {
  K: "#12152a", // outline
  W: "#f3e9d2", // wall
  w: "#d9cbb0", // wall shade
  G: "#ffb347", // lit window
  D: "#2b2118", // door
  S: "#c9d3e2", // stone
  s: "#8fa3bf", // steam, text lines
  A: "#ffb347", // amber
  F: "#ffe08a", // flame, bulbs
  E: "#e8743b", // ember
  R: "#46557f", // roof
  M: "#6fae75", // moss
  C: "#e05a6d", // rose
  L: "#f3e9d2", // paper
  B: "#46557f", // glass, sea
};

const WILLOWBROOK: SiteArt = {
  ground: "street",
  palette: { ...BASE, R: "#6fae75" },
  rows: [
    "......KKKKKKKKKKKK......",
    ".....KRRRRRRRRRRRRK.....",
    "....KRRRRRRRRRRRRRRK....",
    "...KRRRRRRRRRRRRRRRRK...",
    "..KKKKKKKKKKKKKKKKKKKK..",
    "..KWWWWWWWKKKKWWWWWWWK..",
    "..KWKKKKWWKCCKWWKKKKWK..",
    "..KWKGGKWKCCCCKWKGGKWK..",
    "..KWKGGKWKCCCCKWKGGKWK..",
    "..KWKKKKWWKCCKWWKKKKWK..",
    "..KWWWWWWWKKKKWWWWWWWK..",
    "..KwwwwwwwwwwwwwwwwwwK..",
    "..KWKKKKWWKKKKWWKKKKWK..",
    "..KWKGGKWWKDDKWWKGGKWK..",
    "..KWKGGKWWKDDKWWKGGKWK..",
    "..KWKKKKWWKDDKWWKKKKWK..",
    "..KWWWWWWWKDDKWWWWWWWK..",
    "KKKKKKKKKKKKKKKKKKKKKKKK",
  ],
};

const NORTHGATE: SiteArt = {
  ground: "street",
  palette: { ...BASE, w: "#2e3a5c" },
  rows: [
    "..........KKKK..........",
    "........KKSSSSKK........",
    "......KKSSSAASSSKK......",
    "....KKSSSSAAAASSSSKK....",
    "..KKSSSSSSSSSSSSSSSSKK..",
    "..KKKKKKKKKKKKKKKKKKKK..",
    "...KSSSSSSSSSSSSSSSSK...",
    "...KKKKKKKKKKKKKKKKKK...",
    "...KWWwwwWWwwWWwwwWWK...",
    "...KWWKKKWWKKWWKKKWWK...",
    "...KWWGGGWWDDWWGGGWWK...",
    "...KWWGGGWWDDWWGGGWWK...",
    "...KWWKKKWWDDWWKKKWWK...",
    "...KWWwwwWWDDWWwwwWWK...",
    "...KWWwwwWWDDWWwwwWWK...",
    "..KKKKKKKKKKKKKKKKKKKK..",
    "..KSSSSSSSSSSSSSSSSSSK..",
    ".KSSSSSSSSSSSSSSSSSSSSK.",
    "KKKKKKKKKKKKKKKKKKKKKKKK",
  ],
};

const TALLOWMERE: SiteArt = {
  ground: "street",
  palette: { ...BASE, R: "#8a3b12", B: "#5c2a14", W: "#fffaf0" },
  rows: [
    "..KKKKKKKKKKKKKKKKKKKK..",
    "..KRRRRRRRRRRRRRRRRRRK..",
    "..KRAAAAAAAAAAAAAAAARK..",
    "..KRAKAKKAKAKKAKKAKARK..",
    "..KRAAAAAAAAAAAAAAAARK..",
    ".KKKKKKKKKKKKKKKKKKKKKK.",
    ".KEELLEELLEELLEELLEELLK.",
    ".KEELLEELLEELLEELLEELLK.",
    "..KEKEKEKEKEKEKEKEKEKK..",
    "..KWWWWWWWWWWWWWWWWWWK..",
    "..KWKKKKKKKKKWWKKKKKWK..",
    "..KWKBBBFBBBKWWKDDDKWK..",
    "..KWKBBFAFBBKWWKDDDKWK..",
    "..KWKBBBEBBBKWWKDGDKWK..",
    "..KWKBBLLLBBKWWKDDDKWK..",
    "..KWKBBLLLBBKWWKDDDKWK..",
    "..KWKKKKKKKKKWWKDDDKWK..",
    "KKKKKKKKKKKKKKKKKKKKKKKK",
  ],
};

const EMBERLINE: SiteArt = {
  ground: "street",
  palette: { ...BASE, S: "#6b7f9c" },
  rows: [
    ".................ss.....",
    "................ss......",
    ".................ss.....",
    "................KKKK....",
    "................KSSK....",
    "..KKKKKKKKKKKKKKKSSKKK..",
    "..KEEEEEEEEEEEEEEEEEEK..",
    "..KEEEEEEEEEEEEEEEEEEK..",
    "..KKKKKKKKKKKKKKKKKKKK..",
    "..KWWWWWKKKKKKKKWWWWWK..",
    "..KWWWWWKKAFFAKKWWWWWK..",
    "..KWWWWWKKKKKKKKWWWWWK..",
    "..KWKKKKKWKKKKWKKKKKWK..",
    "..KWKGGGKWKDDKWKGGGKWK..",
    "..KWKGGGKWKDDKWKGGGKWK..",
    "..KWKKKKKWKDDKWKKKKKWK..",
    "..KWMMMMMWKDDKWMMMMMWK..",
    "..KWWWWWWWKDDKWWWWWWWK..",
    "KKKKKKKKKKKKKKKKKKKKKKKK",
  ],
};

const HERALD: SiteArt = {
  ground: "water",
  palette: { ...BASE, s: "#6b7f9c" },
  rows: [
    "...KKKKKKKKKKKKKKKKKK...",
    "...KLLLLLLLLLLLLLLLLK...",
    "...KLKKKKKKKKKKKKKKLK...",
    "...KLKAKAAKAKAKAAKKLK...",
    "...KLKKKKKKKKKKKKKKLK...",
    "...KLLLLLLLLLLLLLLLLK...",
    "...KLBBBBBBLsssssssLK...",
    "...KLBBBBBBLLLLLLLLLK...",
    "...KLBBAABBLsssssssLK...",
    "...KLBBBBBBLLLLLLLLLK...",
    "...KLBBBBBBLsssssssLK...",
    "...KLLLLLLLLLLLLLLLLK...",
    "...KLssssssLsssssssLK...",
    "...KLLLLLLLLLLLLLLLLK...",
    "...KLssssssLsssssssLK...",
    "...KLLLLLLLLLLLLLLLLK...",
    "...KKKKKKKKKKKKKKKKKK...",
    ".....KK..........KK.....",
    ".....KK..........KK.....",
  ],
};

const MARQUEE: SiteArt = {
  ground: "street",
  palette: { ...BASE, R: "#e05a6d", W: "#6a4c7a" },
  rows: [
    "....KKKKKKKKKKKKKKKK....",
    "....KRRRRRRRRRRRRRRK....",
    "....KRRRRRRRRRRRRRRK....",
    "..KKKKKKKKKKKKKKKKKKKK..",
    "..KFAFAFAFAFAFAFAFAFAK..",
    "..KAKKKKKKKKKKKKKKKKFK..",
    "..KFKLLKLKLKKLLKLKLKAK..",
    "..KAKKKKKKKKKKKKKKKKFK..",
    "..KFAFAFAFAFAFAFAFAFAK..",
    "..KKKKKKKKKKKKKKKKKKKK..",
    "....KWWWWWWWWWWWWWWK....",
    "....KWKKKKWKKWKKKKWK....",
    "....KWKCCKWDDWKMMKWK....",
    "....KWKCCKWDDWKMMKWK....",
    "....KWKKKKWDDWKKKKWK....",
    "....KWWWWWWDDWWWWWWK....",
    "....KWWWWWWDDWWWWWWK....",
    "KKKKKKKKKKKKKKKKKKKKKKKK",
  ],
};

const PANTRY: SiteArt = {
  ground: "table",
  palette: { ...BASE, S: "#8fa3bf" },
  rows: [
    "..KKKKKKKKKKKKKKKKKKKK..",
    ".KLLLLLLLLLKKLLLLLLLLLK.",
    ".KLAAAAALLLKKLLLsLsLLLK.",
    ".KLLLLLLLLLKKLLKKKKKLLK.",
    ".KLssssssLLKKLKSSSSSKLK.",
    ".KLsssssLLLKKLLSSSSSLLK.",
    ".KLssssssLLKKLLLKKKLLLK.",
    ".KLsssLLLLLKKLLLLLLLLLK.",
    ".KLssssssLLKKLsssssssLK.",
    ".KLLLLLLLLLKKLLLLLLLLLK.",
    ".KKKKKKKKKKKKKKKKKKKKKK.",
  ],
};

const RIVERSIDE: SiteArt = {
  ground: "water",
  palette: { ...BASE, R: "#2e3a5c" },
  rows: [
    "...........KK...........",
    "..........KCCK..........",
    ".........KCCCCK.........",
    ".........KSSSSK.........",
    ".........KSLLSK.........",
    ".........KSLKSK.........",
    ".........KSSSSK.........",
    "...KKKKKKKSSSSKKKKKKK...",
    "...KRRRRRRSSSSRRRRRRK...",
    "...KKKKKKKKKKKKKKKKKK...",
    "...KWWWWWWWWWWWWWWWWK...",
    "...KWKKWKKWKKWKKWKKWK...",
    "...KWGGWGGWDDWGGWGGWK...",
    "...KWGGWGGWDDWGGWGGWK...",
    "...KWKKWKKWDDWKKWKKWK...",
    "...KWWWWWWWDDWWWWWWWK...",
    "..KKKKKKKKKKKKKKKKKKKK..",
    ".SSSSSSSSSSSSSSSSSSSSSS.",
  ],
};

/** A site added in the studio: a plain cottage. */
export const CUSTOM_SITE: SiteArt = {
  ground: "street",
  palette: { ...BASE, R: "#8fa3bf" },
  rows: [
    "...........KK...........",
    ".........KKRRKK.........",
    ".......KKRRRRRRKK.......",
    ".....KKRRRRRRRRRRKK.....",
    "...KKRRRRRRRRRRRRRRKK...",
    "..KKKKKKKKKKKKKKKKKKKK..",
    "...KWWWWWWWWWWWWWWWWK...",
    "...KWKKKKWKKKKWKKKKWK...",
    "...KWKGGKWKDDKWKGGKWK...",
    "...KWKGGKWKDDKWKGGKWK...",
    "...KWKKKKWKDDKWKKKKWK...",
    "...KWWWWWWKDDKWWWWWWK...",
    "KKKKKKKKKKKKKKKKKKKKKKKK",
  ],
};

export const SITE_ART: Record<string, SiteArt> = {
  willowbrook: WILLOWBROOK,
  northgate: NORTHGATE,
  tallowmere: TALLOWMERE,
  emberline: EMBERLINE,
  herald: HERALD,
  marquee: MARQUEE,
  pantry: PANTRY,
  riverside: RIVERSIDE,
};
