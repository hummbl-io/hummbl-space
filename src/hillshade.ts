import type { HeightField } from "./field.ts";

/** Lambert hillshade. Azimuth 315° (NW), altitude 45°. */
export function hillshade(field: HeightField): Float64Array {
  const { width, height, values, zMin, zMax } = field;
  const out = new Float64Array(width * height);
  const zSpan = zMax - zMin || 1;
  const cell = 1 / Math.max(width, height);
  const lx = -Math.SQRT1_2;
  const ly = Math.SQRT1_2;
  const lz = 1;
  const llen = Math.hypot(lx, ly, lz);
  const Lx = lx / llen;
  const Ly = ly / llen;
  const Lz = lz / llen;

  for (let j = 0; j < height; j += 1) {
    for (let i = 0; i < width; i += 1) {
      const il = i === 0 ? i : i - 1;
      const ir = i === width - 1 ? i : i + 1;
      const ju = j === 0 ? j : j - 1;
      const jd = j === height - 1 ? j : j + 1;
      const dzdu =
        ((values[j * width + ir] ?? 0) - (values[j * width + il] ?? 0)) /
        ((ir - il) * cell * zSpan);
      const dzdv =
        ((values[jd * width + i] ?? 0) - (values[ju * width + i] ?? 0)) /
        ((jd - ju) * cell * zSpan);
      const nx = -dzdu;
      const ny = -dzdv;
      const nz = 1;
      const nlen = Math.hypot(nx, ny, nz) || 1;
      const shade = (nx / nlen) * Lx + (ny / nlen) * Ly + (nz / nlen) * Lz;
      out[j * width + i] = Math.max(0.15, Math.min(1, 0.35 + 0.65 * shade));
    }
  }
  return out;
}
