/**
 * Pixel art from row strings, as crisp SVG rectangles. Each run of one colour in a row is
 * one rectangle. Characters listed in `lit` get the class "lit", so CSS can light them.
 */
export function pixelRects(
  rows: readonly string[],
  palette: Record<string, string>,
  { x = 0, y = 0, lit = "", id = "px" }: { x?: number; y?: number; lit?: string; id?: string } = {},
) {
  const rects: React.ReactElement[] = [];
  rows.forEach((row, dy) => {
    let start = 0;
    for (let dx = 1; dx <= row.length; dx++) {
      if (dx < row.length && row[dx] === row[start]) continue;
      const char = row[start];
      const fill = palette[char];
      if (fill) {
        rects.push(
          <rect
            key={`${id}-${dy}-${start}`}
            x={x + start}
            y={y + dy}
            width={dx - start}
            height={1}
            fill={fill}
            className={lit.includes(char) ? "lit" : undefined}
          />,
        );
      }
      start = dx;
    }
  });
  return rects;
}

/** A small pixel icon, sized by its grid; decoration only. */
export function PixelIcon({
  rows,
  palette,
  size = 24,
  className = "",
}: {
  rows: readonly string[];
  palette: Record<string, string>;
  size?: number;
  className?: string;
}) {
  const width = rows[0]?.length ?? 0;
  return (
    <svg
      viewBox={`0 0 ${width} ${rows.length}`}
      width={size}
      height={(size * rows.length) / Math.max(1, width)}
      shapeRendering="crispEdges"
      aria-hidden="true"
      className={`flex-none ${className}`}
    >
      {pixelRects(rows, palette)}
    </svg>
  );
}
