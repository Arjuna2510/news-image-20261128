// THE WORLD — Saturday 28 November 2026.
// Copies the pre-drawn front page (entry.png) to the grader's output
// directory. Deterministic: the same bytes every run, no network, no clock.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(root, "entry.png"), join(outDir, "entry.png"));
