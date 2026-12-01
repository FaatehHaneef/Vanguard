/** Small pixel icons for the trial set-up and results. Decoration only. */

export type Icon = { rows: readonly string[]; palette: Record<string, string> };

const P = "#f3e9d2"; // parchment
const A = "#ffb347"; // amber
const E = "#e8743b"; // ember
const M = "#6fae75"; // moss
const S = "#8fa3bf"; // mist
const K = "#12152a"; // night
const C = "#e05a6d"; // rose

export const ICONS: Record<string, Icon> = {
  compare: {
    palette: { P, A, M },
    rows: [
      "....P....",
      "PPPPPPPPP",
      ".A..P..M.",
      "AAA.P.MMM",
      "AAA.P.MMM",
      "....P....",
      "...PPP...",
    ],
  },
  prompt_only: {
    palette: { P, S },
    rows: [
      "PPPPPPPPP",
      "P.......P",
      "P.SSSSS.P",
      "P.......P",
      "P.SSS...P",
      "PPPPPPPPP",
      ".PP......",
      "P........",
    ],
  },
  gate: {
    palette: { A, K, E },
    rows: [
      "AAAAAAAAA",
      "AAAAAAAAA",
      "AAAAKAAAA",
      "AAAKKKAAA",
      "AAAAKAAAA",
      "EAAAKAAAE",
      ".EAAAAAE.",
      "..EAAAE..",
      "...EAE...",
    ],
  },
  bounded: {
    palette: { P, A, K },
    rows: [
      "...PPP...",
      ".PP...PP.",
      "P..AAA..P",
      "P.AAKAA.P",
      "P..AAA..P",
      ".PP...PP.",
      "...PPP...",
    ],
  },
  verifier: {
    palette: { P, M, S },
    rows: [
      ".PPPP....",
      "P....P...",
      "P...MP...",
      "PM.M.P...",
      "P.M..P...",
      ".PPPP....",
      ".....SS..",
      "......SS.",
      ".......SS",
    ],
  },
  mobile: {
    palette: { P, S, A },
    rows: ["PPPPP", "P...P", "PSSSP", "PSSSP", "PSSSP", "PSSSP", "P...P", "PPAPP", "PPPPP"],
  },
  slow_network: {
    palette: { P, A },
    rows: ["PPPPPPP", ".A...A.", "..AAA..", "...A...", "..A.A..", ".AAAAA.", "PPPPPPP"],
  },
  trap: {
    palette: { A, K },
    rows: ["...A...", "..AAA..", "..AKA..", ".AAKAA.", ".AAAAA.", "AAAKAAA", "AAAAAAA"],
  },
  plus: {
    palette: { A },
    rows: ["..A..", "..A..", "AAAAA", "..A..", "..A.."],
  },
  refused: {
    palette: { C },
    rows: [".CCC.", "C...C", "C..CC", "C.C.C", "CC..C", ".CCC."],
  },
};
