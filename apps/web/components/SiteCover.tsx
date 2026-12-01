import { CUSTOM_SITE, SITE_ART, type Ground } from "@/lib/art/sites";
import { pixelRects } from "./PixelArt";

const W = 64;
const H = 36;
const GROUND_Y = 30;

/** A small deterministic random source, so each site always gets the same sky. */
function seeded(text: string) {
  let state = [...text].reduce((sum, char) => (sum * 31 + char.charCodeAt(0)) >>> 0, 7);
  return () => {
    state = (state * 1664525 + 1013904223) >>> 0;
    return state / 2 ** 32;
  };
}

const SKY: [number, number, string][] = [
  [0, 9, "#12152a"],
  [9, 17, "#1b1f3b"],
  [17, 24, "#2a2748"],
  [24, GROUND_Y, "#3a2f52"],
];

function sky() {
  const rects = SKY.map(([from, to, fill]) => (
    <rect key={`sky-${from}`} x={0} y={from} width={W} height={to - from} fill={fill} />
  ));
  // A dithered row where two bands meet, as in the lobby's backdrop.
  SKY.slice(1).forEach(([from], band) => {
    for (let x = band % 2; x < W; x += 2) {
      rects.push(
        <rect key={`d-${from}-${x}`} x={x} y={from} width={1} height={1} fill={SKY[band][2]} />,
      );
    }
  });
  return rects;
}

function stars(random: () => number) {
  return Array.from({ length: 12 }, (_, index) => {
    const x = Math.floor(random() * W);
    const y = 1 + Math.floor(random() * 14);
    return (
      <rect
        key={`star-${index}`}
        x={x}
        y={y}
        width={1}
        height={1}
        fill={index % 3 === 0 ? "#ffe08a" : "#f3e9d2"}
        className={index % 2 === 0 ? "twinkle" : undefined}
        style={{ animationDelay: `${(index * 0.37) % 3}s` }}
      />
    );
  });
}

function moon(random: () => number) {
  const x = random() < 0.5 ? 5 + Math.floor(random() * 6) : 50 + Math.floor(random() * 6);
  return pixelRects([".MM.", "MMMm", "MMmm", ".mm."], { M: "#f3e9d2", m: "#d9cbb0" }, { x, y: 3, id: "moon" });
}

function skyline(random: () => number) {
  const rects = [];
  for (let x = 0; x < W; ) {
    const width = 3 + Math.floor(random() * 5);
    const height = 2 + Math.floor(random() * 6);
    rects.push(
      <rect key={`far-${x}`} x={x} y={GROUND_Y - height} width={width} height={height} fill="#262a4a" />,
    );
    x += width;
  }
  return rects;
}

function ground(kind: Ground) {
  const rows = H - GROUND_Y;
  if (kind === "water") {
    return [
      <rect key="water" x={0} y={GROUND_Y} width={W} height={rows} fill="#2e3a5c" />,
      <rect key="edge" x={0} y={GROUND_Y} width={W} height={1} fill="#46557f" />,
      ...[3, 13, 27, 41, 55].map((x, index) => (
        <rect
          key={`wave-${x}`}
          x={x}
          y={GROUND_Y + 2 + (index % 3)}
          width={4}
          height={1}
          fill="#8fa3bf"
          className="shimmer"
          style={{ animationDelay: `${index * 0.5}s` }}
        />
      )),
    ];
  }
  if (kind === "table") {
    return [
      <rect key="table" x={0} y={GROUND_Y} width={W} height={rows} fill="#5c2a14" />,
      <rect key="edge" x={0} y={GROUND_Y} width={W} height={1} fill="#8a3b12" />,
      <rect key="grain1" x={4} y={GROUND_Y + 3} width={18} height={1} fill="#8a3b12" />,
      <rect key="grain2" x={34} y={GROUND_Y + 4} width={22} height={1} fill="#8a3b12" />,
    ];
  }
  return [
    <rect key="road" x={0} y={GROUND_Y} width={W} height={rows} fill="#2e3a5c" />,
    <rect key="kerb" x={0} y={GROUND_Y} width={W} height={1} fill="#46557f" />,
    ...Array.from({ length: 8 }, (_, index) => (
      <rect key={`dash-${index}`} x={2 + index * 8} y={GROUND_Y + 3} width={4} height={1} fill="#8fa3bf" />
    )),
  ];
}

function streetProps() {
  const lamp = pixelRects(
    ["KGK", ".K.", ".K.", ".K.", ".K.", ".K.", ".K.", ".K.", ".K.", "KKK"],
    { K: "#12152a", G: "#ffb347" },
    { x: 8, y: GROUND_Y - 10, lit: "G", id: "lamp" },
  );
  const tree = pixelRects(
    ["..MMM..", ".MMMMM.", "MMMmMMM", "MMMMMmM", ".MmMMM.", "..MMM..", "...T...", "...T...", "...T..."],
    { M: "#6fae75", m: "#4f8a5a", T: "#5c2a14" },
    { x: 51, y: GROUND_Y - 9, id: "tree" },
  );
  return [
    <rect key="glow" x={6} y={GROUND_Y - 12} width={7} height={5} fill="#ffb347" opacity={0.18} className="lit-halo" />,
    ...lamp,
    ...tree,
  ];
}

/** The cover for one site: its building at dusk. Decoration only. */
export function SiteCover({ siteId, className = "" }: { siteId: string; className?: string }) {
  const art = SITE_ART[siteId] ?? CUSTOM_SITE;
  const random = seeded(siteId);
  const width = art.rows[0].length;
  return (
    <svg
      viewBox={`0 0 ${W} ${H}`}
      preserveAspectRatio="xMidYMid slice"
      shapeRendering="crispEdges"
      aria-hidden="true"
      className={`block h-full w-full ${className}`}
    >
      {sky()}
      {stars(random)}
      {moon(random)}
      {skyline(random)}
      {ground(art.ground)}
      {art.ground === "street" ? streetProps() : null}
      {pixelRects(art.rows, art.palette, {
        x: Math.floor((W - width) / 2),
        y: GROUND_Y - art.rows.length,
        lit: "G",
        id: "building",
      })}
    </svg>
  );
}
