import type { Mark } from "../types.ts";
import { HUMMBL_LLC_MARK } from "./hummbl-llc.ts";
import {
  HUMMBL_SPACE_REPO_MARK,
  HUMMBL_TOPOGRAPHY_REPO_MARK,
  HUMMBL_TOPOLOGY_REPO_MARK,
} from "./repos.ts";

/** All observed marks. Countries are not in this list. */
export const OBSERVED_MARKS: Mark[] = [
  HUMMBL_LLC_MARK,
  HUMMBL_SPACE_REPO_MARK,
  HUMMBL_TOPOGRAPHY_REPO_MARK,
  HUMMBL_TOPOLOGY_REPO_MARK,
];
